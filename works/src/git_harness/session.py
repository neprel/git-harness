"""Target resolution, descriptors and serialized runtime registration.

Native discovery stays in adapters. A descriptor is portable; local process proof
is deliberately separate and never establishes native reachability by itself.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import stat
import subprocess
import sys
import tempfile
import time
import uuid
from collections.abc import Iterator, Mapping
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, dataclass, field
from dataclasses import replace as dataclass_replace
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING

import namer
import psutil

from .defaults import DEFAULTS, Environment
from .errors import ExitCode, GitHarnessError
from .processes import ProcessIdentity
from .validation import endpoint_url, nonempty

if TYPE_CHECKING:
    from .harnesses.base import Harness


@dataclass(frozen=True)
class RuntimeOwner:
    agent_id: str
    process: ProcessIdentity
    runtime_id: str = field(default="", compare=False, repr=False)
    generation: str = field(default="", repr=False)

    def __post_init__(self):
        if not isinstance(self.generation, str) or (
            self.generation and not re.fullmatch(r"[0-9a-f]{32}", self.generation)
        ):
            raise ValueError("invalid private owner generation")


@dataclass(frozen=True)
class NativeSession:
    harness: str
    session_id: str
    launch_directory: Path
    endpoints: Mapping[str, str] = field(default_factory=dict)
    history_path: Path | None = None
    owner: RuntimeOwner | None = None
    history_context: str | None = field(default=None, repr=False)
    runtime_context: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class RegistrationReceipt:
    descriptor: dict
    owner: RuntimeOwner | None = None


@dataclass(frozen=True)
class Target:
    path: Path
    launch_directory: Path

    @property
    def runtime_directory(self) -> Path:
        return self.path.parent / f".{self.path.name}.runtime"


def invalid(message: str, *, user_message: str | None = None) -> GitHarnessError:
    return GitHarnessError(
        "invalid_registration", message, ExitCode.INVALID, user_message=user_message
    )


def resolve_target(
    value: str, launch_directory: Path, environment: Environment, *, create: bool = False
) -> Target:
    """Freeze paths and conventions once; symlink aliases share a mutation lock."""
    source = Path(value)
    if not source.is_absolute():
        source = launch_directory / source
    source = source.resolve()
    if source.is_file():
        return Target(source, source.parent)
    if not source.is_dir() and (
        source.name == environment.session_file or source.suffix.lower() == ".json"
    ):
        if create and (
            source.exists() or not source.parent.is_dir() or source.suffix.lower() != ".json"
        ):
            raise invalid("registration destination requires an existing parent directory")
        return Target(source, source.parent)
    if source.is_dir() or not source.exists():
        candidates = (
            source / environment.session_file,
            (source if source.name == environment.session_dir else source / environment.session_dir)
            / environment.session_file,
        )
        path = next((p for p in candidates if p.is_file()), None)
        if path is None:
            path = candidates[-1]
            if create and not source.is_dir():
                raise invalid("target launch directory must exist")
            if path.exists():
                raise invalid("registration destination is not a regular file")
        path = path.resolve()
        # Directory lookup has two conventional layouts. A symlink out of those
        # layouts gives no unambiguous native launch directory; require a file target.
        if path.parent not in (source, source / environment.session_dir):
            raise invalid("ambiguous registration layout; use an explicit file target")
        launch = path.parent.parent if path.parent.name == environment.session_dir else path.parent
        return Target(path, launch)
    raise invalid("target must be an existing directory or a regular registration file")


def _object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate JSON field")
        value[key] = item
    return value


def _read_json(path: Path) -> dict:
    # Keep public descriptor parsing semantics, but never wait for a FIFO writer
    # before discovering that the opened object is not a regular JSON file.
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    try:
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            raise ValueError("expected regular JSON file")
        with os.fdopen(descriptor, "r", encoding="utf-8", closefd=False) as stream:
            data = json.load(stream, object_pairs_hook=_object)
        if not isinstance(data, dict):
            raise ValueError("expected JSON object")
        return data
    except (ValueError, UnicodeError) as exc:
        raise invalid("file must contain an unambiguous UTF-8 JSON object") from exc
    finally:
        os.close(descriptor)


def read_registration(target: Target) -> dict:
    try:
        return validate_registration(_read_json(target.path))
    except FileNotFoundError as error:
        raise GitHarnessError(
            "invalid_registration",
            "target has no registration file",
            ExitCode.INVALID,
            user_message="Agent not found. Start it in the target directory.",
        ) from error


def validate_registration(data: dict) -> dict:
    try:
        for key in ("agent_id", "harness"):
            nonempty(data[key])
        if "session_id" in data or "transports" in data:
            raise ValueError("unsupported descriptor schema")
        if data["harness"] == "tmux" or not isinstance(data.get(data["harness"]), dict):
            raise ValueError("missing selected harness")
        selected = data[data["harness"]]
        if not (data["harness"] == "antigravity" and set(selected) == {"api_address"}):
            nonempty(selected["session_id"])
        if "triggers" in data:
            from .triggers import validate_definitions

            validate_definitions(data["triggers"])
        for key, record in data.items():
            if key in {"agent_id", "harness", "triggers"}:
                continue
            if not isinstance(record, dict):
                raise ValueError("invalid harness record")
            if not (key == "antigravity" and set(record) == {"api_address"}):
                nonempty(record["pane_id"] if key == "tmux" else record["session_id"])
            for name, value in record.items():
                nonempty(value)
                if name == "url":
                    endpoint_url(value)
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise invalid("descriptor has invalid identity or endpoint fields") from exc
    return data


def native_session(target: Target, data: dict, owner: RuntimeOwner | None = None) -> NativeSession:
    from . import local_state

    record = data[data["harness"]]
    if "session_id" not in record:
        raise GitHarnessError(
            "native_pending", "Native has not selected a conversation", ExitCode.UNAVAILABLE
        )
    endpoints = {key: value for key, value in record.items() if key != "session_id"}
    endpoints.update({f"tmux_{k}": v for k, v in data.get("tmux", {}).items()})
    entry = _proofs(target).get(_digest(data))
    captured = owner_from_entry(data, entry)[0]
    if owner is not None and captured != owner:
        raise invalid("selected local session differs from captured owner")
    matches = [
        value
        for value in local_state.bindings(target, local_state.load(target))
        if (value["harness"], value["session_id"]) == (data["harness"], record["session_id"])
    ]
    owned = [
        value
        for value in matches
        if entry is not None
        and local_state.generation(value.get("owner")) == local_state.generation(entry["owner"])
    ]
    if owned:
        matches = owned
        if entry is not None and any(
            local_state.owner(value["owner"]) != local_state.owner(entry["owner"])
            or value["boot"] != entry["boot"]
            for value in owned
        ):
            raise invalid("selected native source differs from its local process record")
    contexts = {
        (value["launch_directory"], value.get("history_context"), value.get("runtime_context"))
        for value in matches
    }
    if len(contexts) > 1:
        raise invalid("saved native source has ambiguous local bindings")
    context = next(iter(contexts)) if contexts else None
    return NativeSession(
        data["harness"],
        record["session_id"],
        Path(context[0])
        if context
        else Path(entry["launch_directory"])
        if entry and "launch_directory" in entry
        else target.launch_directory,
        endpoints,
        owner=captured,
        history_context=context[1] if context else None,
        runtime_context=context[2] if context else None,
    )


def retained_native_sessions(
    target: Target, harness: str | None = None, session_id: str | None = None
) -> tuple[NativeSession, ...]:
    """Former-source locators never establish the current selected owner."""
    from . import local_state

    result = []
    for value in local_state.bindings(target, local_state.load(target)):
        if (harness is not None and value["harness"] != harness) or (
            session_id is not None and value["session_id"] != session_id
        ):
            continue
        native = local_state.native(target, value)
        if value.get("boot") != local_boot():
            native = dataclass_replace(native, owner=None)
        if native not in result:
            result.append(native)
    return tuple(result)


def _context_owner(data, record):
    """Validate the original tuple without deriving current authority or liveness."""
    owner = RuntimeOwner(**{**record, "process": ProcessIdentity(**record["process"])})
    if (
        owner.agent_id != data["agent_id"]
        or not isinstance(owner.runtime_id, str)
        or not owner.runtime_id
        or type(owner.process.pid) is not int
        or owner.process.pid <= 0
        or type(owner.process.created_at) not in (int, float)
        or not math.isfinite(owner.process.created_at)
        or owner.process.created_at <= 0
    ):
        raise ValueError
    return owner


def _native_contexts(target, data, proof):
    """Read locators anchored only in this exact selected descriptor proof."""
    if proof is None:
        return {}
    if "native_contexts" not in proof:
        from . import local_state

        result = {}
        saved_bindings = (
            proof["bindings"]
            if "bindings" in proof
            else local_state.bindings(target, local_state.load(target))
        )
        for name, slot in data.items():
            if not isinstance(slot, dict) or name in {"tmux", "triggers"}:
                continue
            matches = [
                item
                for item in saved_bindings
                if item["harness"] == name
                and item["session_id"] == slot["session_id"]
                and item.get("history_context") is not None
            ]
            if name == data["harness"]:
                matches = [
                    item
                    for item in matches
                    if local_state.generation(item.get("owner"))
                    == local_state.generation(proof["owner"])
                ]
                if any(
                    local_state.owner(item["owner"]) != local_state.owner(proof["owner"])
                    or item["boot"] != proof["boot"]
                    for item in matches
                ):
                    raise invalid("selected native source differs from its local process record")
            if not matches:
                continue
            locators = {(item["launch_directory"], item["history_context"]) for item in matches}
            if len(locators) != 1:
                raise invalid("native source has ambiguous local origins")
            item = matches[-1]
            owner = local_state.owner(item["owner"])
            descriptor = (
                data
                if name == data["harness"]
                else {"agent_id": owner.agent_id, "harness": name, name: slot}
            )
            result[name] = {
                "target": str(target.path),
                "descriptor": descriptor,
                "boot": item["boot"],
                "owner": item["owner"],
                "launch_directory": item["launch_directory"],
                "history_context": item["history_context"],
            }
        return result
    try:
        _context_owner(data, proof["owner"])
        if not valid_boot_proof(proof["boot"]):
            raise ValueError
        contexts = proof["native_contexts"]
        if not isinstance(contexts, dict):
            raise ValueError
        for harness, context in contexts.items():
            if not isinstance(context, dict) or set(context) != {
                "target",
                "descriptor",
                "boot",
                "owner",
                "launch_directory",
                "history_context",
            }:
                raise ValueError
            saved = validate_registration(context["descriptor"])
            if (
                saved["harness"] != harness
                or saved[harness]["session_id"] != data[harness]["session_id"]
                or context["target"] != str(target.path.resolve())
                or not valid_boot_proof(context["boot"])
                or not isinstance(context["history_context"], str)
                or not context["history_context"].strip()
                or "\0" in context["history_context"]
            ):
                raise ValueError
            _context_owner(saved, context["owner"])
            cwd = Path(context["launch_directory"])
            if not cwd.is_absolute() or str(cwd.resolve()) != context["launch_directory"]:
                raise ValueError
            if harness == data["harness"] and (
                not same_registration(saved, data)
                or context["owner"] != proof["owner"]
                or context["boot"] != proof["boot"]
            ):
                raise ValueError
        return contexts
    except (KeyError, TypeError, ValueError, OSError, RuntimeError, GitHarnessError) as error:
        raise invalid("captured native context binding is unverified") from error


def local_boot() -> str:
    return _os_boot(sys.platform)


@lru_cache(maxsize=3)
def _os_boot(platform_name: str) -> str:
    """Stable OS boot proof; never use uuid.getnode's random fallback.

    A kernel boot UUID survives minimal PATH and differs across machine boots.
    Cache only for this running kernel instance. Other platforms, including
    Windows, remain unverified and fail closed instead of inventing boot proof.
    """
    try:
        if platform_name == "darwin":
            result = subprocess.run(
                ["/usr/sbin/sysctl", "-n", "kern.bootsessionuuid"],
                capture_output=True,
                text=True,
                timeout=2,
                check=True,
            )
            value = str(uuid.UUID(result.stdout.strip()))
        elif platform_name.startswith("linux"):
            value = str(uuid.UUID(Path("/proc/sys/kernel/random/boot_id").read_text().strip()))
        else:
            raise ValueError("unsupported local boot proof")
        if uuid.UUID(value).int == 0:
            raise ValueError("empty kernel boot UUID")
        return "os-boot-v1:" + hashlib.sha256(f"{platform_name}:{value}".encode()).hexdigest()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise GitHarnessError(
            "uncertain_owner", "local OS boot identity cannot be verified", ExitCode.UNCERTAIN
        ) from exc


def valid_boot_proof(value: object) -> bool:
    return isinstance(value, str) and re.fullmatch(r"os-boot-v1:[0-9a-f]{64}", value) is not None


def process_alive(identity: ProcessIdentity) -> bool | None:
    try:
        process = psutil.Process(identity.pid)
        return process.create_time() == identity.created_at and process.status() not in {
            psutil.STATUS_ZOMBIE,
            psutil.STATUS_DEAD,
        }
    except psutil.NoSuchProcess:
        return False
    except psutil.AccessDenied:
        return None


def _bytes(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def registration_identity(data: dict | None) -> dict | None:
    """Exclude only mutable saved definitions, never native/endpoint/unknown fields."""
    return (
        None if data is None else {key: value for key, value in data.items() if key != "triggers"}
    )


def same_registration(left: dict | None, right: dict | None) -> bool:
    return registration_identity(left) == registration_identity(right)


def _digest(data: dict) -> str:
    return hashlib.sha256(_bytes(registration_identity(data))).hexdigest()


def _proofs(target: Target) -> dict:
    from . import local_state

    value = local_state.load(target)
    if value is None:
        return {}
    if value.get("version") == 2:
        # Existing internal callers use descriptor keys; the stored pair itself
        # contains ordinary descriptors, not a hash/enrollment admission ledger.
        return {
            _digest(record["descriptor"]): {
                **record["entry"],
                "bindings": local_state.bindings(target, value),
            }
            for record in reversed(local_state.pairs(value))
        }
    entries = value.get("entries", value)
    if not isinstance(entries, dict) or any(
        not isinstance(entry, dict) for entry in entries.values()
    ):
        raise local_state.unknown()
    return entries


def current_session(target, adapters, timeout, *, data=None, environment=None):
    """Capture one fresh Native association; saved origins supply location only."""
    from . import history_origins
    from .harnesses.base import DiscoverRequest, DiscoverResult, Unsupported
    from .runtime import Budget

    budget = Budget(timeout)
    captured = read_registration(target) if data is None else data
    if not same_registration(read_registration(target), captured):
        raise GitHarnessError("owner_changed", "selected conversation changed", ExitCode.CONFLICT)
    harness = captured["harness"]
    sid = captured[harness].get("session_id")
    if sid is None:
        raise GitHarnessError(
            "native_pending", "Native has not selected a conversation", ExitCode.UNAVAILABLE
        )
    adapter = adapters.get(harness)
    if adapter is None or adapter.name != harness:
        raise GitHarnessError(
            "unsupported", "selected harness is unsupported", ExitCode.UNSUPPORTED
        )
    try:
        origins = tuple(
            native for native in history_origins.load(target)
            if (native.harness, native.session_id) == (harness, sid)
        )
    except (OSError, ValueError, GitHarnessError):
        # Preserve unreadable old data unchanged. A Native-owned live endpoint
        # may still provide its current context without that historical hint.
        origins = ()
    if not origins:
        origins = (NativeSession(harness, sid, target.launch_directory),)
    results = []
    for origin in origins:
        result = adapter.discover(DiscoverRequest(
            origin.launch_directory, dict(os.environ if environment is None else environment), sid,
            {key: value for key, value in captured[harness].items() if key != "session_id"},
            history_context=origin.history_context, registration_path=target.path,
            timeout=budget.remaining(),
        ))
        budget.remaining()
        if isinstance(result, Unsupported):
            continue
        if not isinstance(result, DiscoverResult) or not result.evidence:
            raise invalid("native discovery returned no current association")
        native = result.session
        if (
            (native.harness, native.session_id) != (harness, sid)
            or not isinstance(native.launch_directory, Path)
            or not native.launch_directory.is_absolute()
            or native.launch_directory.resolve() != native.launch_directory
            or (origin.history_context is not None
                and native.launch_directory != origin.launch_directory)
            or not isinstance(native.owner, RuntimeOwner)
            or not isinstance(native.owner.process, ProcessIdentity)
            or type(native.owner.process.pid) is not int
            or native.owner.process.pid <= 0
            or process_alive(native.owner.process) is not True
        ):
            raise GitHarnessError(
                "uncertain_owner", "selected Native association changed", ExitCode.UNCERTAIN
            )
        native = dataclass_replace(
            native, owner=dataclass_replace(native.owner, agent_id=captured["agent_id"])
        )
        if native not in results:
            results.append(native)
    if not same_registration(read_registration(target), captured):
        raise GitHarnessError("owner_changed", "selected conversation changed", ExitCode.CONFLICT)
    if len(results) != 1:
        raise GitHarnessError(
            "native_unavailable", "current Native session is unavailable or ambiguous",
            ExitCode.UNCERTAIN,
        )
    return results[0]



def same_native_recipient(left: NativeSession, right: NativeSession) -> bool:
    """Compare only the captured Native action target, never history or activation epochs."""
    return (
        left.owner is not None and right.owner is not None
        and left.owner.agent_id == right.owner.agent_id
        and left.owner.process == right.owner.process
        and (left.harness, left.session_id, left.launch_directory)
        == (right.harness, right.session_id, right.launch_directory)
        and {key: value for key, value in left.endpoints.items()
             if key in {"socket", "url", "api_address"}}
        == {key: value for key, value in right.endpoints.items()
            if key in {"socket", "url", "api_address"}}
    )

def registered_owner(target: Target, data: dict) -> tuple[RuntimeOwner | None, bool | None]:
    return owner_from_entry(data, _proofs(target).get(_digest(data)))


def portable_predecessor(target: Target, data: dict | None, *, snapshot=None) -> bool:
    """A copied provenance-only descriptor is not a local native binding."""
    if data is None or _proofs(target).get(_digest(data)) is not None:
        return False
    from .history import HistoryStore, SourceIdentity

    if snapshot is None:
        snapshot = HistoryStore(target).snapshot()
    source = SourceIdentity(data["harness"], data[data["harness"]]["session_id"])
    return bool(
        snapshot is not None
        and snapshot.version == 2
        and source.key in snapshot.portable_sessions
        and source.key not in snapshot.sessions
        and not retained_native_sessions(target, source.harness, source.session_id)
    )


def owner_from_entry(data, proof):
    if proof is None:
        return None, None
    try:
        if not valid_boot_proof(proof["boot"]):
            # Prior random-node proof cannot establish this machine or boot.
            # Keep it uncertain; never treat an unknown proof version as dead.
            return None, None
        if proof["boot"] != local_boot():
            return None, False
        owner = RuntimeOwner(
            **{**proof["owner"], "process": ProcessIdentity(**proof["owner"]["process"])}
        )
        if (
            owner.agent_id != data["agent_id"]
            or not isinstance(owner.runtime_id, str)
            or not isinstance(owner.generation, str)
            or type(owner.process.pid) is not int
            or owner.process.pid <= 0
            or not math.isfinite(owner.process.created_at)
        ):
            raise ValueError
        return owner, process_alive(owner.process)
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise invalid("invalid local runtime ownership proof") from exc


def atomic_json(path: Path, data: dict) -> None:
    """Replace only after a complete, private, fsynced temporary file exists."""
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(_bytes(data))
            stream.flush()
            os.fsync(stream.fileno())
        # A bootstrap consumer can remove its temporary directory as soon as
        # replace exposes ready. Retain the directory FD before publication so
        # that durability does not depend on reopening the consumed path.
        directory = (
            None
            if os.name == "nt"
            else os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        )
        try:
            os.replace(name, path)
            if directory is not None:
                os.fsync(directory)
        finally:
            if directory is not None:
                os.close(directory)
    finally:
        Path(name).unlink(missing_ok=True)


def _runtime_directory(target: Target) -> Path:
    folder = target.runtime_directory
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    ignore = folder / ".gitignore"
    try:
        descriptor = os.open(ignore, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        pass
    else:
        with os.fdopen(descriptor, "w") as stream:
            stream.write("*\n")
    return folder


@contextmanager
def mutation_lock(target: Target, timeout: float) -> Iterator[None]:
    """OS lock releases on process death; no stale PID can remove a live lock."""
    folder = _runtime_directory(target)
    descriptor = os.open(folder / "mutation.lock", os.O_RDWR | os.O_CREAT, 0o600)
    deadline = time.monotonic() + timeout
    locked = False
    try:
        while not locked:
            try:
                if os.name == "nt":
                    import msvcrt

                    os.lseek(descriptor, 0, os.SEEK_SET)
                    msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
            except (BlockingIOError, PermissionError):
                if time.monotonic() >= deadline:
                    raise GitHarnessError(
                        "lock_timeout", "target mutation lock is busy", ExitCode.UNCERTAIN
                    ) from None
                time.sleep(min(0.01, max(0, deadline - time.monotonic())))
        yield
    finally:
        # Closing the handle releases the OS lock, including on failure.
        os.close(descriptor)


def _new_id(previous: str | None) -> str:
    for _ in range(100):
        # unique-namer calls the approved animal category "animals".
        value = namer.generate(category="animals", suffix_length=DEFAULTS.agent_suffix_length)
        if value != previous:
            return value
    raise GitHarnessError("id_collision", "could not generate a distinct agent identifier")


def process_descends(identity: ProcessIdentity, ancestor: ProcessIdentity) -> bool:
    if identity == ancestor:
        return process_alive(identity) is True
    try:
        process = psutil.Process(identity.pid)
        return process.create_time() == identity.created_at and any(
            p.pid == ancestor.pid and p.create_time() == ancestor.created_at
            for p in process.parents()
        )
    except psutil.Error:
        return False


def _launch_handoff(target, previous, session, *, expected=None) -> bool:
    """Associate actual native ancestry with the ordinary captured launch actor."""
    from . import local_state

    value = local_state.launch_record(target)
    if value is None:
        try:
            value = _read_json(target.runtime_directory / "launch.json")
        except (OSError, GitHarnessError):
            return False
    if session.owner is None:
        return False
    try:
        if (
            (expected is not None and value != expected)
            or value["boot"] != local_boot()
            or not (
                same_registration(value.get("previous"), previous)
                if isinstance(value.get("previous"), dict)
                else value.get("previous") == (_digest(previous) if previous is not None else None)
            )
            or value["harness"] != session.harness
            or value.get("session_id") not in (None, session.session_id)
        ):
            return False
        parent = local_state.identity(value["parent"])
        actor = local_state.identity(value.get("helper") or value.get("child"))
        if (
            process_alive(parent) is not True
            or process_alive(actor) is not True
            or session.owner.process == parent
        ):
            return False
        if actor != parent:
            actual = psutil.Process(actor.pid).parent()
            if actual is None or ProcessIdentity(actual.pid, actual.create_time()) != parent:
                return False
        return process_descends(session.owner.process, actor)
    except (KeyError, ValueError, TypeError, OSError, psutil.Error, GitHarnessError):
        return False


def _capture_launch_intent(target, previous, native):
    from . import local_state

    value = local_state.launch_record(target)
    if value is not None:
        return value if _launch_handoff(target, previous, native, expected=value) else None
    path = target.runtime_directory / "launch.json"
    try:
        value = _read_json(path)
        return value if _launch_handoff(target, previous, native, expected=value) else None
    except (OSError, ValueError, TypeError, GitHarnessError):
        return None


def _remove_launch_intent(target, expected) -> bool:
    """Caller holds the target lock; never clear another helper/launch actor."""
    from . import local_state

    current = local_state.launch_record(target)
    if current is not None:
        if current["parent"] != expected["parent"] or current.get("child") != expected.get("child"):
            return False
        local_state.write_launch(target, None)
        return True
    return True


def _complete_launch_intent(target, previous, native, data, captured) -> bool:
    # Publication itself captures the first original receipt. No challenge,
    # acknowledgement or descriptor-hash admission is involved.
    from . import local_state

    current = local_state.launch_record(target)
    if current is None and captured is not None:
        path = target.runtime_directory / "launch.json"
        if (
            path.exists()
            and _read_json(path) == captured
            and same_registration(read_registration(target), data)
            and _launch_handoff(target, previous, native, expected=captured)
        ):
            path.unlink()
            return True
    receipt = current.get("receipt") if current is not None else None
    return bool(
        receipt is not None
        and receipt["harness"] == native.harness
        and receipt["session_id"] == native.session_id
    )


def register(
    target: Target,
    session: NativeSession,
    adapter: Harness,
    timeout: float,
    *,
    adapters: Mapping[str, Harness] | None = None,
    return_receipt: bool = False,
    retired_owner: RuntimeOwner | None = None,
    descriptor_only: bool = False,
    _prepare_session=None,
) -> dict | RegistrationReceipt:
    """Retire outside the target lock, then publish the revalidated original handoff."""
    from . import local_state
    from .harnesses.base import ProbeRequest, ProbeResult
    from .processes import (
        _prepare_worker_stop,
        _record,
        _resource_owner,
        _worker_state,
        read_workers,
    )
    from .runtime import Budget

    budget = Budget(timeout)

    nonempty(session.session_id)
    nonempty(session.harness)
    if (session.owner is None and (not descriptor_only or retired_owner is not None)) or (
        session.owner is not None and process_alive(session.owner.process) is not True
    ):
        raise local_state.unknown("new native process cannot be verified")
    with ExitStack() as locks:
        locks.enter_context(mutation_lock(target, budget.remaining()))
        if _prepare_session is not None:
            session = _prepare_session(session)
        previous = read_registration(target) if target.path.exists() else None
        pending_generation = None
        state = local_state.load(target)
        closing = local_state.launch_record(target)
        if (
            closing is not None
            and closing.get("finalizing") is True
            and closing["boot"] == local_boot()
            and process_alive(local_state.identity(closing["parent"])) is not False
        ):
            raise GitHarnessError(
                "owner_finalizing", "managed original owner is still finalizing", ExitCode.CONFLICT
            )
        if state is not None and state.get("version") == 2 and state.get("current") is not None:
            candidate = state["current"]
            if not same_registration(candidate["descriptor"], previous):
                proposed = local_state.owner(candidate["entry"]["owner"])
                pending_alive = (
                    process_alive(proposed.process)
                    if candidate["entry"]["boot"] == local_boot()
                    else False
                )
                if pending_alive is not False:
                    selected = candidate["descriptor"]
                    if (
                        pending_alive is not True
                        or session.owner is None
                        or proposed.process != session.owner.process
                        or selected["harness"] != session.harness
                        or selected[session.harness]["session_id"] != session.session_id
                    ):
                        raise local_state.unknown(
                            "unfinished publication may belong to a live session"
                        )
                    observed = adapter.probe(
                        ProbeRequest(session, budget.remaining(), registration_path=target.path)
                    )
                    if not isinstance(observed, ProbeResult) or observed.available is not True:
                        raise local_state.unknown("unfinished native selection is unknown")
                    pending_generation = proposed.generation
        old_entry = _proofs(target).get(_digest(previous)) if previous else None
        old_owner, alive = registered_owner(target, previous) if previous else (None, False)
        if (
            session.owner is not None
            and session.owner.generation
            and old_owner is not None
            and session.owner.generation != old_owner.generation
        ):
            raise local_state.unknown("captured registration belongs to an older owner generation")
        if (
            retired_owner is not None
            and previous is not None
            and (
                previous["harness"] != session.harness
                or previous[session.harness]["session_id"] != session.session_id
            )
        ):
            # A fresh different SID follows the ordinary native transition path.
            # Only a same-SID return needs the captured pre-transition label.
            retired_owner = None
        if retired_owner is not None and (
            old_owner != retired_owner or retired_owner.process != session.owner.process
        ):
            raise local_state.unknown("observed transition belongs to an older owner generation")
        transition = False
        if (
            old_owner is not None
            and session.owner is not None
            and alive is True
            and old_owner.process == session.owner.process
            and previous["harness"] == session.harness
            and (
                previous[session.harness]["session_id"] != session.session_id
                or retired_owner is not None
            )
        ):
            # Native adapters must independently observe the selected root/SID;
            # a manual alternate SID or a saved transcript is not a transition.
            observed = adapter.probe(
                ProbeRequest(session, budget.remaining(), registration_path=target.path)
            )
            transition = isinstance(observed, ProbeResult) and observed.available is True
            if (
                not same_registration(read_registration(target), previous)
                or process_alive(session.owner.process) is not True
            ):
                raise local_state.unknown("native session changed during registration")
        captured_launch = _capture_launch_intent(target, previous, session)
        if retired_owner is not None:
            if not transition:
                raise local_state.unknown("native root transition is not verified")
            pending_generation = pending_generation or uuid.uuid4().hex
        data, _ = _prepare_registration(
            target,
            session,
            adapter,
            budget.remaining(),
            adapters=adapters,
            revoked_replacement=transition,
        )
        same_owner = (
            old_owner is not None
            and session.owner is not None
            and alive is True
            and old_owner.process == session.owner.process
            and previous["harness"] == session.harness
            and previous[session.harness]["session_id"] == session.session_id
            and retired_owner is None
        )
        admitted_owner = (
            dataclass_replace(
                session.owner,
                agent_id=data["agent_id"],
                generation=pending_generation
                or (old_owner.generation if same_owner else "")
                or uuid.uuid4().hex,
            )
            if session.owner is not None
            else None
        )
        if (
            old_owner is not None
            and admitted_owner != old_owner
            and any(read_workers(target, kind) for kind in ("watchers", "timers"))
        ):
            complete_stop = _prepare_worker_stop(
                target,
                budget.remaining(),
                expected_owner=old_owner,
                agent_id=old_owner.agent_id,
                session_id=previous[previous["harness"]]["session_id"],
                adapters=adapters,
                _locked=True,
            )
            locks.close()
            complete_stop()
            locks.enter_context(mutation_lock(target, budget.remaining()))
            latest = read_registration(target) if target.path.exists() else None
            if (
                not same_registration(latest, previous)
                or registered_owner(target, latest)[0] != old_owner
                or _proofs(target).get(_digest(latest)) != old_entry
            ):
                raise local_state.unknown("original registration changed during worker retirement")
            closing = local_state.launch_record(target)
            if (
                closing is not None
                and closing.get("finalizing") is True
                and closing["boot"] == local_boot()
                and process_alive(local_state.identity(closing["parent"])) is not False
            ):
                raise GitHarnessError(
                    "owner_finalizing",
                    "managed original owner is still finalizing",
                    ExitCode.CONFLICT,
                )
            for kind in ("watchers", "timers"):
                for report in read_workers(target, kind):
                    if report["status"] == "unknown":
                        raise local_state.unknown("worker set changed during retirement")
                    record = _record(report, kind)
                    resource = _resource_owner(_worker_state(target, record)["owner"])
                    if (
                        resource.agent_id == old_owner.agent_id
                        and resource.process == old_owner.process
                    ):
                        raise local_state.unknown(
                            "original runtime started another worker during retirement"
                        )
            # Rebuild from the latest configuration, without adopting a successor.
            data, previous = _prepare_registration(
                target,
                session,
                adapter,
                budget.remaining(),
                adapters=adapters,
                revoked_replacement=transition,
            )
            captured_launch = _capture_launch_intent(target, previous, session)
        if transition or pending_generation is not None:
            observed = adapter.probe(
                ProbeRequest(session, budget.remaining(), registration_path=target.path)
            )
            if (
                not isinstance(observed, ProbeResult)
                or observed.available is not True
                or not same_registration(
                    read_registration(target) if target.path.exists() else None, previous
                )
                or process_alive(session.owner.process) is not True
            ):
                raise local_state.unknown("native selection changed before publication")
        entry = (
            {
                "boot": local_boot(),
                "owner": asdict(admitted_owner),
                "launch_directory": str(session.launch_directory.resolve()),
            }
            if session.owner is not None
            else None
        )
        state = local_state.publication(target, data, entry, previous, old_entry, session)
        # For identical public bytes the atomic private replacement IS the
        # generation commit. Changed descriptors retain the prior-pair recovery.
        budget.remaining()
        atomic_json(target.runtime_directory / "owners.json", state)
        if not same_registration(previous, data):
            target.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            atomic_json(target.path, data)
        if session.owner is not None:
            _complete_launch_intent(target, previous, session, data, captured_launch)
        return RegistrationReceipt(data, admitted_owner) if return_receipt else data


def _prepare_registration(
    target, session, adapter, timeout, *, adapters=None, revoked_replacement=False
):
    from .harnesses.base import ProbeRequest, ProbeResult, Unsupported

    # A hook can wait behind another mutation. Verify after lock acquisition,
    # rather than admitting evidence that became stale while waiting.
    if session.owner is not None and (process_alive(session.owner.process) is not True):
        raise GitHarnessError(
            "uncertain_owner", "new runtime process cannot be verified", ExitCode.UNCERTAIN
        )
    previous = read_registration(target) if target.path.exists() else None
    same = False
    if previous:
        old_owner, alive = registered_owner(target, previous)
        same = (
            alive is True
            and old_owner is not None
            and session.owner is not None
            and old_owner.process == session.owner.process
            and previous["harness"] == session.harness
            and previous[session.harness]["session_id"] == session.session_id
        )
        if not same:
            if alive is True and not revoked_replacement:
                raise GitHarnessError(
                    "live_owner", "target belongs to another live runtime", ExitCode.CONFLICT
                )
            handoff = False
            from . import local_state

            intent = local_state.launch_record(target)
            if intent is None:
                legacy = target.runtime_directory / "launch.json"
                if legacy.exists() or legacy.is_symlink():
                    try:
                        intent = _read_json(legacy)
                    except GitHarnessError as error:
                        raise local_state.unknown("legacy launch association is invalid") from error
            if intent is not None and intent.get("receipt") is None and not revoked_replacement:
                handoff = _launch_handoff(target, previous, session)
                if not handoff:
                    raise GitHarnessError(
                        "uncertain_owner", "launch association is unverified", ExitCode.UNCERTAIN
                    )
            portable = handoff and portable_predecessor(target, previous)
            if (alive is None or handoff) and not portable:
                # A dead local process does not exclude a native server.
                # Every valid run handoff needs a fresh native probe too.
                # A restored cross-harness descriptor requires an exact live
                # run handoff, then fresh old-session proof via its own adapter.
                old_adapter = adapter
                if previous["harness"] != adapter.name:
                    old_adapter = (adapters or {}).get(previous["harness"])
                    if (
                        old_adapter is None
                        or old_adapter.name != previous["harness"]
                        or not handoff
                    ):
                        raise GitHarnessError(
                            "uncertain_owner",
                            "previous runtime is unverified",
                            ExitCode.UNCERTAIN,
                        )
                try:
                    probe = old_adapter.probe(
                        ProbeRequest(
                            native_session(target, previous), timeout, registration_path=target.path
                        )
                    )
                except (OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
                    raise GitHarnessError(
                        "uncertain_owner",
                        "previous native runtime probe failed",
                        ExitCode.UNCERTAIN,
                    ) from exc
                if (
                    isinstance(probe, Unsupported)
                    or not isinstance(probe, ProbeResult)
                    or probe.available is None
                ):
                    raise GitHarnessError(
                        "uncertain_owner", "previous runtime is unverified", ExitCode.UNCERTAIN
                    )
                if probe.available is not False:
                    raise GitHarnessError(
                        "live_owner", "target has a reachable native session", ExitCode.CONFLICT
                    )
                if not same_registration(read_registration(target), previous) or (
                    handoff
                    and (
                        not _launch_handoff(target, previous, session)
                        or registered_owner(target, previous)[1] is True
                    )
                ):
                    raise GitHarnessError(
                        "owner_changed",
                        "launch handoff changed during verification",
                        ExitCode.CONFLICT,
                    )
    data = dict(previous or {})
    data["agent_id"] = previous["agent_id"] if previous else _new_id(None)
    data["harness"] = session.harness
    # All endpoint fields describe a runtime, unlike native session IDs.
    for key, record in tuple(data.items()):
        if isinstance(record, dict):
            if key == "triggers":
                continue
            if key == "tmux":
                del data[key]
            else:
                data[key] = {"session_id": record["session_id"]}
    record = {"session_id": session.session_id}
    for key in ("socket", "url"):
        if key in session.endpoints:
            record[key] = nonempty(session.endpoints[key])
            if key == "url":
                endpoint_url(record[key])
    data[session.harness] = record
    if "tmux_pane_id" in session.endpoints:
        data["tmux"] = {"pane_id": nonempty(session.endpoints["tmux_pane_id"])}
        if "tmux_socket" in session.endpoints:
            data["tmux"]["socket"] = nonempty(session.endpoints["tmux_socket"])
    return data, previous


def discover_session(
    target: Target,
    adapters: Mapping[str, Harness],
    environment: Mapping[str, str],
    *,
    harness: str | None = None,
    session_id: str | None = None,
    endpoints: Mapping[str, str] | None = None,
    native_endpoints: Mapping[str, Mapping[str, str]] | None = None,
    hook: str | None = None,
    hook_payload: Mapping | None = None,
    no_tmux: bool = False,
) -> NativeSession:
    """Select exactly one verified discovery, or a fully explicit native identity.

    A different explicit native ID is never enriched with caller endpoints.
    Hook discovery must include stable runtime process evidence from the adapter.
    """
    from .harnesses.base import DiscoverRequest, Unsupported

    if hook and harness and hook != harness:
        raise invalid("hook and harness disagree")
    selected = hook or harness
    overrides = native_endpoints or {}
    if selected and any(name != selected and fields for name, fields in overrides.items()):
        raise invalid("endpoint options belong to a different harness")
    explicit = dict(endpoints or {})
    if no_tmux:
        explicit = {k: v for k, v in explicit.items() if not k.startswith("tmux_")}
    results = []
    for name, adapter in adapters.items():
        if selected and name != selected:
            continue
        result = adapter.discover(
            DiscoverRequest(
                target.launch_directory,
                dict(environment),
                session_id,
                {**explicit, **overrides.get(name, {})},
                hook_payload,
            )
        )
        if isinstance(result, Unsupported):
            continue
        native = result.session
        if (
            not result.evidence
            or native.harness != name
            or native.launch_directory.resolve() != target.launch_directory
        ):
            raise invalid("discovery has no verified identity or disagrees with the launch target")
        if session_id and native.session_id != session_id:
            # Keep the explicit identity; discard every automatically discovered endpoint.
            continue
        if not native.owner:
            raise GitHarnessError(
                "uncertain_owner", "discovery has no runtime ownership evidence", ExitCode.UNCERTAIN
            )
        results.append(native)
    if len(results) > 1:
        raise GitHarnessError(
            "ambiguous_discovery", "multiple current sessions were discovered", ExitCode.CONFLICT
        )
    if results:
        native = results[0]
        merged = {**native.endpoints, **explicit, **overrides.get(native.harness, {})}
        if no_tmux:
            merged = {k: v for k, v in merged.items() if not k.startswith("tmux_")}
        return NativeSession(
            native.harness,
            native.session_id,
            target.launch_directory,
            merged,
            history_path=native.history_path,
            owner=native.owner,
            runtime_context=native.runtime_context,
            history_context=native.history_context,
        )
    if selected and session_id and not hook:
        return NativeSession(
            selected,
            session_id,
            target.launch_directory,
            {**explicit, **overrides.get(selected, {})},
        )
    raise GitHarnessError(
        "unsupported", "no verified current session discovery is available", ExitCode.UNSUPPORTED
    )


def check_registration(
    target: Target,
    adapters: Mapping[str, Harness],
    timeout: float,
    environment: Environment | None = None,
) -> dict:
    """Read only. Neither a saved descriptor nor OS proof establishes reachability."""
    from .harnesses.base import Activity, ProbeRequest, ProbeResult, probe_reason
    from .history import HistoryStore
    from .processes import read_workers
    from .runtime import Budget

    budget = Budget(timeout)
    last = None
    reason = None
    available, status = None, Activity.UNKNOWN
    descriptor_captured = False
    try:
        budget.remaining()
        data = read_registration(target)
        last = data
        descriptor_captured = True
        if "session_id" not in data[data["harness"]]:
            raise GitHarnessError(
                "native_pending", "Native has not selected a conversation", ExitCode.UNAVAILABLE
            )
        native = current_session(target, adapters, budget.remaining(), data=data)
        adapter = adapters[native.harness]
        result = adapter.probe(
            ProbeRequest(native, budget.remaining(), registration_path=target.path)
        )
        if (
            isinstance(result, ProbeResult)
            and isinstance(result.status, Activity)
            and (result.available is None or type(result.available) is bool)
        ):
            available, status = result.available, result.status
            reason = probe_reason(result)
        budget.remaining()
        after = read_registration(target)
        last = after
        if not same_registration(data, after):
            available, status, reason = None, Activity.UNKNOWN, None
    except FileNotFoundError:
        available, status, reason = None, Activity.UNKNOWN, None
    except GitHarnessError as error:
        if error.code == "invalid_trigger_config" or (
            error.code == "invalid_registration" and not descriptor_captured
        ):
            raise
        available, status, reason = None, Activity.UNKNOWN, None
    except (OSError, ValueError, TypeError, subprocess.SubprocessError):
        available, status, reason = None, Activity.UNKNOWN, None
    if last is None:
        raise GitHarnessError(
            "uncertain_snapshot", "no complete valid registration snapshot", ExitCode.UNCERTAIN
        )
    data = last
    if available is None:
        status = Activity.UNKNOWN
    transports = [{"name": "native", "available": available}]
    if "tmux" in data:
        transports.append({"name": "tmux", "available": None})
    report = {
        "reason": reason,
        "target": str(target.path),
        "agent_id": data["agent_id"],
        "harness": data["harness"],
        "session_id": data[data["harness"]].get("session_id"),
        "available": available,
        "status": str(status),
        "transports": transports,
        "watchers": read_workers(target, "watchers"),
        "timers": read_workers(target, "timers"),
        "history": HistoryStore(target, environment).status(),
    }

    if data.get("triggers"):
        from .triggers import summaries

        report["saved_triggers"] = summaries(target, data, report)
    if time.monotonic() > budget.deadline:
        report.update(available=None, status=str(Activity.UNKNOWN), reason=None)
        report["transports"][0]["available"] = None
    return report
