"""Harness-neutral configuration edits and selective ownership operations."""

import copy
import json
import os
import re
import stat
import tempfile
from collections.abc import Callable, Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace
from pathlib import Path

from .errors import ExitCode, GitHarnessError

_TEMPORARY_PREFIX = ContextVar("configuration_temporary_prefix", default=".git-harness-config-")


def configuration_prefix(environment):
    prefix = ".git-harness-config-"
    while any(
        value.casefold().startswith(prefix)
        for value in (environment.session_dir, environment.session_file)
    ):
        prefix += "_"
    return prefix


@contextmanager
def configuration_temporaries(environment):
    """Bind helper staging names to the same startup snapshot as ignore rules."""
    token = _TEMPORARY_PREFIX.set(configuration_prefix(environment))
    try:
        yield
    finally:
        _TEMPORARY_PREFIX.reset(token)


def invalid(message="configuration is invalid"):
    return GitHarnessError("invalid_configuration", message, ExitCode.INVALID)


def conflict(message="configuration changed during installation"):
    return GitHarnessError("configuration_conflict", message, ExitCode.CONFLICT)


def _existing(path: Path):
    if not path.exists():
        if path.is_symlink():
            raise invalid("configuration has a dangling symlink")
        return None, None
    if not path.is_file():
        raise invalid("configuration must be a regular file")
    return path.read_bytes(), stat.S_IMODE(path.stat().st_mode)


def _destination(path: Path) -> Path:
    try:
        for component in (path, *path.parents):
            if component.is_symlink() and not component.exists():
                raise invalid("configuration has a dangling symlink")
        for parent in path.parents:
            if parent.exists() and not parent.is_dir():
                raise invalid("configuration parent must be a directory")
        return path.resolve()
    except RuntimeError as error:
        raise invalid("configuration has a symlink loop") from error


@dataclass(frozen=True)
class FileEdit:
    """Byte-preserving no-op; atomic referent replacement preserves symlink objects."""

    path: Path
    destination: Path
    before: bytes | None
    after: bytes
    mode: int | None

    @classmethod
    def text(cls, path: Path, update: Callable[[str], str]):
        path = path.absolute()
        destination = _destination(path)
        before, mode = _existing(path)
        try:
            text = before.decode("utf-8") if before is not None else ""
            after = update(text).encode("utf-8")
        except (UnicodeError, ValueError, TypeError, AttributeError) as error:
            raise invalid("configuration must contain valid UTF-8 text") from error
        return cls(path, destination, before, after, mode)

    @classmethod
    def bytes(cls, path: Path, after: bytes):
        path = path.absolute()
        destination = _destination(path)
        before, mode = _existing(path)
        if not isinstance(after, bytes):
            raise invalid("configuration resource must contain bytes")
        return cls(path, destination, before, after, mode)

    @property
    def action(self):
        return (
            "unchanged"
            if self.before == self.after
            else ("create" if self.before is None else "update")
        )

    def validate(self):
        if _destination(self.path) != self.destination or _existing(self.path) != (
            self.before,
            self.mode,
        ):
            raise conflict()
        for parent in self.destination.parents:
            if parent.exists() and not parent.is_dir():
                raise invalid("configuration parent must be a directory")

    def apply(self):
        self.validate()
        if self.action == "unchanged":
            return
        self.destination.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(
            prefix=_TEMPORARY_PREFIX.get(), dir=self.destination.parent
        )
        try:
            with os.fdopen(descriptor, "wb") as output:
                if self.mode is not None:
                    if hasattr(os, "fchmod"):
                        os.fchmod(output.fileno(), self.mode)
                    else:
                        os.chmod(temporary, self.mode)
                output.write(self.after)
                output.flush()
                os.fsync(output.fileno())
            self.validate()
            os.replace(temporary, self.destination)
        finally:
            Path(temporary).unlink(missing_ok=True)


def managed_block(text: str, block: str, begin: str, end: str) -> str:
    """Replace only a unique complete marked block; preserve all outside bytes."""
    opening = list(re.finditer(rf"^{re.escape(begin)}(?=\r?$)", text, re.MULTILINE))
    closing = list(re.finditer(rf"^{re.escape(end)}(?=\r?$)", text, re.MULTILINE))
    if text.count(begin) != len(opening) or text.count(end) != len(closing):
        raise invalid("managed configuration markers must occupy complete lines")
    newline = "\r\n" if "\r\n" in text else "\n"
    replacement = block.strip("\n").replace("\n", newline)
    if not opening and not closing:
        separator = "" if not text else (newline if text.endswith("\n") else newline * 2)
        return text + separator + replacement + newline
    if len(opening) != 1 or len(closing) != 1 or closing[0].start() <= opening[0].start():
        raise invalid("managed configuration markers are incomplete or ambiguous")
    return text[: opening[0].start()] + replacement + text[closing[0].end() :]


def owned_entries(existing: list, replacements: Sequence, owns: Callable[[object], bool]) -> list:
    """Replace only adapter-identified entries in one array; no recursive array merge."""
    if not isinstance(existing, list):
        raise invalid("managed configuration entries must be an array")
    result, inserted = [], False
    for entry in existing:
        if owns(entry):
            if not inserted:
                result.extend(copy.deepcopy(replacements))
                inserted = True
        else:
            result.append(copy.deepcopy(entry))
    if not inserted:
        result.extend(copy.deepcopy(replacements))
    return result


def json_edit(path: Path, update: Callable[[dict], dict]) -> FileEdit:
    """Strict generic JSON object I/O; adapters own structure, paths and ownership."""
    edit = FileEdit.bytes(path, b"")

    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                raise invalid("configuration JSON has duplicate keys")
            result[key] = value
        return result

    def bad_constant(_):
        raise invalid("configuration JSON has non-finite values")

    try:
        before = (
            json.loads(
                edit.before.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_constant
            )
            if edit.before is not None
            else {}
        )
    except (UnicodeError, ValueError, RecursionError) as error:
        raise invalid("configuration JSON is invalid") from error
    if not isinstance(before, dict):
        raise invalid("configuration JSON must contain an object")
    after = update(copy.deepcopy(before))
    if not isinstance(after, dict):
        raise invalid("configuration update must produce an object")
    if after == before and edit.before is not None:
        return replace(edit, after=edit.before)
    try:
        encoded = (json.dumps(after, ensure_ascii=False, allow_nan=False, indent=2) + "\n").encode(
            "utf-8"
        )
    except (UnicodeError, ValueError, TypeError, RecursionError) as error:
        raise invalid("configuration update is invalid JSON") from error
    return replace(edit, after=encoded)


def resource_edit(path: Path, content: bytes, signature: bytes) -> FileEdit:
    """Adapter-owned resource upgrades; never replace a conflicting user file."""
    if not isinstance(signature, bytes) or not signature:
        raise invalid("a resource requires an ownership signature")
    if not isinstance(content, bytes) or not content.startswith(signature):
        raise invalid("resource content lacks its ownership signature")
    edit = FileEdit.bytes(path, content)
    if edit.before is not None and edit.before != content and not edit.before.startswith(signature):
        raise conflict("resource path contains user-owned content")
    return edit
