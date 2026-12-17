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
from contextlib import contextmanager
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
    from .activation import ActivationInvocation, Enrollment
    from .harnesses.base import Harness


@dataclass(frozen=True)
class RuntimeOwner:
    agent_id: str
    process: ProcessIdentity
    runtime_id: str


@dataclass(frozen=True)
class NativeSession:
    harness: str
    session_id: str
    launch_directory: Path
    endpoints: Mapping[str, str] = field(default_factory=dict)
    history_path: Path | None = None
    owner: RuntimeOwner | None = None
    invocation: ActivationInvocation | None = None
    enrollment: Enrollment | None = None
    history_context: str | None = field(default=None, repr=False)


@dataclass(frozen=True)
class RegistrationReceipt:
    descriptor: dict
    enrollment: Enrollment | None


@dataclass(frozen=True)
class Target:
    path: Path
    launch_directory: Path

    @property
    def runtime_directory(self) -> Path:
        return self.path.parent / f".{self.path.name}.runtime"


def invalid(message: str) -> GitHarnessError:
    return GitHarnessError("invalid_registration", message, ExitCode.INVALID)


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
        raise invalid("target has no registration file") from error


def validate_registration(data: dict) -> dict:
    try:
        for key in ("agent_id", "harness"):
            nonempty(data[key])
        if "session_id" in data or "transports" in data:
            raise ValueError("unsupported descriptor schema")
        if data["harness"] == "tmux" or not isinstance(data.get(data["harness"]), dict):
            raise ValueError("missing selected harness")
        nonempty(data[data["harness"]]["session_id"])
        for key, record in data.items():
            if key in {"agent_id", "harness"}:
                continue
            if not isinstance(record, dict):
                raise ValueError("invalid harness record")
            nonempty(record["pane_id"] if key == "tmux" else record["session_id"])
            for name, value in record.items():
                nonempty(value)
                if name == "url":
                    endpoint_url(value)
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise invalid("descriptor has invalid identity or endpoint fields") from exc
    return data


_UNREAD = object()


def native_session(
    target: Target, data: dict, owner: RuntimeOwner | None = None, *, enrollment=_UNREAD
) -> NativeSession:
    if enrollment is _UNREAD:
        from .activation import binding

        enrollment = binding(target, data)
    record = data[data["harness"]]
    endpoints = {key: value for key, value in record.items() if key != "session_id"}
    endpoints.update({f"tmux_{k}": v for k, v in data.get("tmux", {}).items()})
    proof = _proofs(target).get(_digest(data))
    context = _native_contexts(target, data, proof).get(data["harness"])
    if context is not None:
        if read_registration(target) != data:
            raise invalid("captured native context is not the selected descriptor")
        verified_owner = owner_from_entry(data, proof)[0]
        if owner is not None and owner != verified_owner:
            raise invalid("captured native context differs from selected owner")
        owner = verified_owner
        if (
            enrollment is not None
            and context["launch_directory"] != enrollment.owner.key.launch_directory
        ):
            raise invalid("captured native directory differs from selected enrollment")
    return NativeSession(
        data["harness"],
        record["session_id"],
        Path(enrollment.owner.key.launch_directory)
        if enrollment is not None
        else Path(context["launch_directory"])
        if context
        else target.launch_directory,
        endpoints,
        owner=owner,
        enrollment=enrollment,
        history_context=context["history_context"] if context else None,
    )


def retained_native_sessions(
    target: Target, harness: str | None = None, session_id: str | None = None
) -> tuple[NativeSession, ...]:
    """Former-source routing only; never recover selected/current authority."""
    from .activation import known_enrollments

    enrolled = tuple(
        NativeSession(
            value.owner.key.harness,
            value.owner.key.session_id,
            Path(value.owner.key.launch_directory),
            enrollment=value,
        )
        for value in known_enrollments(target)
        if (harness is None or value.owner.key.harness == harness)
        and (session_id is None or value.owner.key.session_id == session_id)
    )
    data = read_registration(target) if target.path.exists() else None
    if data is None:
        return enrolled
    contexts = _native_contexts(target, data, _proofs(target).get(_digest(data)))
    result = list(enrolled)
    for name, context in contexts.items():
        saved = context["descriptor"]
        sid = saved[name]["session_id"]
        if (harness is not None and name != harness) or (
            session_id is not None and sid != session_id
        ):
            continue
        matches = [n for n in enrolled if (n.harness, n.session_id) == (name, sid)]
        if matches:
            attached = False
            for native in matches:
                from .activation import runtime_owner

                if runtime_owner(native.enrollment) == _context_owner(saved, context["owner"]):
                    if context["boot"] != native.enrollment.owner.key.boot:
                        raise invalid("captured native boot differs from retained enrollment")
                    if str(native.launch_directory) != context["launch_directory"]:
                        raise invalid("captured native directory differs from retained enrollment")
                    result[result.index(native)] = dataclass_replace(
                        native, history_context=context["history_context"]
                    )
                    attached = True
            if not attached:
                raise invalid("captured native context differs from retained enrollment")
            continue
        result.append(
            NativeSession(
                name,
                sid,
                Path(context["launch_directory"]),
                {k: v for k, v in saved[name].items() if k != "session_id"},
                owner=owner_from_entry(saved, context)[0],
                history_context=context["history_context"],
            )
        )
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
    if proof is None or "native_contexts" not in proof:
        return {}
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
                saved != data
                or context["owner"] != proof["owner"]
                or context["boot"] != proof["boot"]
            ):
                raise ValueError
        return contexts
    except (KeyError, TypeError, ValueError, OSError, RuntimeError, GitHarnessError) as error:
        raise invalid("captured native context binding is unverified") from error


def _capture_native_contexts(target, previous, entry, data, session, proof):
    """Carry committed saved sources and capture existing fields before publication."""
    contexts = {
        name: context
        for name, context in (_native_contexts(target, previous, entry) if previous else {}).items()
        if name in data and context["descriptor"][name]["session_id"] == data[name]["session_id"]
    }
    if not (previous == data and entry is not None and entry.get("owner") == proof.get("owner")):
        contexts.pop(session.harness, None)
    if session.history_context is not None:
        contexts[session.harness] = {
            "target": str(target.path.resolve()),
            "descriptor": data,
            "boot": proof["boot"],
            "owner": proof["owner"],
            "launch_directory": str(session.launch_directory.resolve()),
            "history_context": session.history_context,
        }
    if contexts:
        proof = {**proof, "native_contexts": contexts}
        _native_contexts(target, data, proof)
        if "activation" in proof and session.harness in contexts:
            from .activation import entry_enrollment

            enrolled = entry_enrollment(target, data, proof)
            if contexts[session.harness]["launch_directory"] != enrolled.owner.key.launch_directory:
                raise invalid("captured native directory differs from enrollment")
    return proof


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


def _digest(data: dict) -> str:
    return hashlib.sha256(_bytes(data)).hexdigest()


def _proofs(target: Target) -> dict:
    path = target.runtime_directory / "owners.json"
    if not path.exists():
        return {}
    from .activation import _private_read, known_enrollments, uncertain

    try:
        raw = _private_read(path, private=None)
        if "version" in raw or "entries" in raw:
            if (
                set(raw) != {"version", "entries", "enrollments"}
                or type(raw["version"]) is not int
                or raw["version"] != 1
                or not isinstance(raw["entries"], dict)
                or any(
                    not isinstance(key, str)
                    or re.fullmatch(r"[0-9a-f]{64}", key) is None
                    or not isinstance(value, dict)
                    for key, value in raw["entries"].items()
                )
            ):
                raise ValueError
            known_enrollments(target)
            return raw["entries"]
        return raw
    except (OSError, ValueError, TypeError) as error:
        raise uncertain("local ownership file schema is unverified") from error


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
            or not owner.runtime_id
            or type(owner.process.pid) is not int
            or owner.process.pid <= 0
            or not math.isfinite(owner.process.created_at)
        ):
            raise ValueError
        return owner, process_alive(owner.process)
    except (KeyError, TypeError, ValueError) as exc:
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


def _launch_handoff(
    target: Target, previous: dict | None, session: NativeSession, *, expected=None
) -> bool:
    """Local launch evidence gates a fresh old-adapter probe, never replaces it."""
    path = target.runtime_directory / "launch.json"
    if session.owner is None or not path.is_file() or path.is_symlink():
        return False
    try:
        value = _read_json(path)
        if (
            (expected is not None and value != expected)
            or type(value["version"]) is not int
            or value["version"] != 1
            or not valid_boot_proof(value["boot"])
            or value["boot"] != local_boot()
            or value["previous"] != (_digest(previous) if previous is not None else None)
            or value["harness"] != session.harness
            or value["session_id"] not in (None, session.session_id)
        ):
            return False
        parent, child = (ProcessIdentity(**value[key]) for key in ("parent", "child"))
        for identity in (parent, child):
            if (
                type(identity.pid) is not int
                or identity.pid <= 0
                or type(identity.created_at) not in {int, float}
                or not math.isfinite(identity.created_at)
                or identity.created_at <= 0
                or process_alive(identity) is not True
            ):
                return False
        if parent == child or session.owner.process == parent:
            return False
        # The recorded direct child must still belong to the recorded launcher.
        process = psutil.Process(child.pid).parent()
        if process is None or (process.pid, process.create_time()) != (
            parent.pid,
            parent.created_at,
        ):
            return False
        return process_descends(session.owner.process, child)
    except (KeyError, ValueError, TypeError, OSError, psutil.Error, GitHarnessError):
        return False


def _capture_launch_intent(target, previous, native):
    from .activation import _private_read

    try:
        value = _private_read(target.runtime_directory / "launch.json")
        if set(value) != {
            "version",
            "boot",
            "parent",
            "child",
            "previous",
            "harness",
            "session_id",
        }:
            return None
        return value if _launch_handoff(target, previous, native, expected=value) else None
    except (OSError, ValueError, TypeError, GitHarnessError):
        return None


def _remove_launch_intent(target, expected) -> bool:
    """Caller holds target lock. Never unlink another or unverified spawn record."""
    from .activation import _private_read
    from .history import _fsync_directory

    path = target.runtime_directory / "launch.json"
    try:
        if _private_read(path) != expected:
            return False
    except FileNotFoundError:
        return False
    path.unlink()
    _fsync_directory(path.parent)
    return True


def _complete_launch_intent(target, previous, native, data, captured, enrollment=None) -> bool:
    """Retire an exact successful spawn synchronously with its published proof."""
    from .activation import binding, runtime_owner

    if captured is None or data == previous or native.owner is None:
        return False
    try:
        if (
            read_registration(target) != data
            or data["harness"] != native.harness
            or data[native.harness]["session_id"] != native.session_id
            or not _launch_handoff(target, previous, native, expected=captured)
        ):
            return False
        owner, alive = registered_owner(target, data)
        if alive is not True or owner is None or owner.process != native.owner.process:
            return False
        bound = binding(target, data)
        if enrollment is not None and bound != enrollment:
            return False
        expected_owner = (
            runtime_owner(bound)
            if bound is not None
            else RuntimeOwner(data["agent_id"], native.owner.process, native.owner.runtime_id)
        )
        return owner == expected_owner and _remove_launch_intent(target, captured)
    except (OSError, ValueError, TypeError, KeyError, GitHarnessError):
        # Registration is already published; failed acknowledgment remains unresolved.
        return False


def register(
    target: Target,
    session: NativeSession,
    adapter: Harness,
    timeout: float,
    *,
    adapters: Mapping[str, Harness] | None = None,
    return_receipt: bool = False,
) -> dict | RegistrationReceipt:
    """Publish a descriptor only with verified current or explicit native identity."""
    nonempty(session.session_id)
    nonempty(session.harness)
    from .activation import (
        Budget,
        binding,
        intent_path,
        predecessor_enrollment,
        private_runtime,
        register_locked,
        supported,
    )

    budget = Budget(timeout)
    if (
        supported(adapter)
        or session.invocation is not None
        or intent_path(target).exists()
        or intent_path(target).is_symlink()
    ):
        private_runtime(target)
    with mutation_lock(target, timeout):
        previous = read_registration(target) if target.path.exists() else None
        if previous is not None:
            predecessor_adapter = (adapters or {}).get(previous["harness"])
            if predecessor_adapter is None and previous["harness"] == adapter.name:
                predecessor_adapter = adapter
            if supported(predecessor_adapter):
                predecessor_enrollment(
                    target,
                    previous,
                    _proofs(target).get(_digest(previous)),
                    require_verified_legacy=True,
                    session=session,
                )
        launch_intent = _capture_launch_intent(target, previous, session)
        if (
            supported(adapter)
            or session.invocation is not None
            or intent_path(target).exists()
            or intent_path(target).is_symlink()
            or (
                previous is not None
                and binding(target, previous) is not None
                and registered_owner(target, previous)[1] is not False
            )
        ):
            data, enrollment = register_locked(target, session, adapter, budget, adapters=adapters)
            _complete_launch_intent(target, previous, session, data, launch_intent, enrollment)
            return RegistrationReceipt(data, enrollment) if return_receipt else data
        data, previous = _prepare_registration(target, session, adapter, timeout, adapters=adapters)
        from .activation import known_enrollments

        ledger = known_enrollments(target)
        if ledger and (previous is None or data["agent_id"] != previous["agent_id"]):
            used_labels = {value.owner.agent_id for value in ledger}
            if previous is not None:
                used_labels.add(previous["agent_id"])
            for _ in range(100):
                if data["agent_id"] not in used_labels:
                    break
                data["agent_id"] = _new_id(data["agent_id"])
            else:
                raise GitHarnessError("id_collision", "could not generate a fresh owner label")
        # Commit proof first, retaining the previous digest until descriptor replace.
        # A failed replace therefore leaves both previous descriptor and proof valid.
        proofs = {}
        if previous:
            old_proof = _proofs(target).get(_digest(previous))
            if old_proof:
                proofs[_digest(previous)] = old_proof
        if session.owner:
            proof = asdict(session.owner)
            proof["agent_id"] = data["agent_id"]
            proofs[_digest(data)] = _capture_native_contexts(
                target,
                previous,
                _proofs(target).get(_digest(previous)) if previous else None,
                data,
                session,
                {"boot": local_boot(), "owner": proof},
            )
        elif session.history_context is not None:
            raise invalid("captured native context requires a verified registration owner")
        if ledger:
            # This legacy path has no new activation authority, but must not forget old writers.
            retained = _proofs(target)
            retained.update(proofs)
            proofs = {
                "version": 1,
                "entries": retained,
                "enrollments": [asdict(value) for value in ledger],
            }
            from .activation import _write

            _write(target.runtime_directory / "owners.json", proofs)
        else:
            from .activation import MAX_FILE

            if (
                any("native_contexts" in entry for entry in proofs.values())
                and len(_bytes(proofs)) > MAX_FILE
            ):
                raise invalid("captured native contexts exceed ownership capacity")
            atomic_json(target.runtime_directory / "owners.json", proofs)
        target.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        atomic_json(target.path, data)
        _complete_launch_intent(target, previous, session, data, launch_intent)
        return RegistrationReceipt(data, None) if return_receipt else data


def _prepare_registration(
    target, session, adapter, timeout, *, adapters=None, revoked_replacement=False, agent_id=None
):
    from .harnesses.base import ProbeRequest, ProbeResult, Unsupported

    # A hook can wait behind another mutation. Verify after lock acquisition,
    # rather than admitting evidence that became stale while waiting.
    if session.owner is not None and (
        not session.owner.runtime_id or process_alive(session.owner.process) is not True
    ):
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
            and old_owner.runtime_id == session.owner.runtime_id
            and previous["harness"] == session.harness
            and previous[session.harness]["session_id"] == session.session_id
        )
        if not same:
            if alive is True and not revoked_replacement:
                raise GitHarnessError(
                    "live_owner", "target belongs to another live runtime", ExitCode.CONFLICT
                )
            handoff = False
            intent = target.runtime_directory / "launch.json"
            if intent.exists() or intent.is_symlink():
                handoff = _launch_handoff(target, previous, session)
                if not handoff:
                    raise GitHarnessError(
                        "uncertain_owner", "launch handoff is unverified", ExitCode.UNCERTAIN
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
                if read_registration(target) != previous or (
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
    data["agent_id"] = agent_id or (
        previous["agent_id"] if same else _new_id(previous["agent_id"] if previous else None)
    )
    data["harness"] = session.harness
    # All endpoint fields describe a runtime, unlike native session IDs.
    for key, record in tuple(data.items()):
        if isinstance(record, dict):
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
        if not native.owner or not native.owner.runtime_id:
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
            invocation=native.invocation,
            enrollment=native.enrollment,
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
    from .activation import (
        ActivationState,
        Budget,
        _pair_equal,
        captured_enrollment,
        read_pair,
        supported,
        verify,
    )
    from .harnesses.base import Activity, ProbeRequest, ProbeResult
    from .history import HistoryStore
    from .processes import read_workers

    budget = Budget(timeout)
    last = None
    available, status = None, Activity.UNKNOWN
    for _attempt in range(2):
        descriptor_captured = False
        try:
            budget.remaining()
            data = read_registration(target)
            last = data
            descriptor_captured = True
            entry = _proofs(target).get(_digest(data))
            enrollment = captured_enrollment(target, data, entry)
            owner, _ = owner_from_entry(data, entry)
            native = native_session(target, data, owner, enrollment=enrollment)
            adapter = adapters.get(native.harness)
            state = verify(adapter, enrollment, budget) if enrollment is not None else None
            if enrollment is None and supported(adapter):
                available, status = None, Activity.UNKNOWN
            elif enrollment is not None and state != ActivationState.CURRENT:
                available, status = (
                    (False, Activity.OFFLINE)
                    if state == ActivationState.REVOKED
                    else (None, Activity.UNKNOWN)
                )
            else:
                result = (
                    adapter.probe(
                        ProbeRequest(native, budget.remaining(), registration_path=target.path)
                    )
                    if adapter
                    else None
                )
                available, status = None, Activity.UNKNOWN
                if (
                    isinstance(result, ProbeResult)
                    and isinstance(result.status, Activity)
                    and (result.available is None or type(result.available) is bool)
                ):
                    available, status = result.available, result.status
            budget.remaining()
            after = read_pair(target)
            if after[0] is not None:
                last = after[0]
            budget.remaining()
            if _pair_equal((data, entry), after):
                break
            available, status = None, Activity.UNKNOWN
        except FileNotFoundError:
            available, status = None, Activity.UNKNOWN
        except GitHarnessError as error:
            if error.code == "invalid_registration" and not descriptor_captured:
                raise
            available, status = None, Activity.UNKNOWN
            break
        except (OSError, ValueError, TypeError, subprocess.SubprocessError):
            available, status = None, Activity.UNKNOWN
            break
    else:
        available, status = None, Activity.UNKNOWN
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
        "target": str(target.path),
        "agent_id": data["agent_id"],
        "harness": data["harness"],
        "session_id": data[data["harness"]]["session_id"],
        "available": available,
        "status": str(status),
        "transports": transports,
        "watchers": read_workers(target, "watchers"),
        "timers": read_workers(target, "timers"),
        "history": HistoryStore(target, environment).status(),
    }

    if time.monotonic() > budget.deadline:
        report.update(available=None, status=str(Activity.UNKNOWN))
        report["transports"][0]["available"] = None
    return report
