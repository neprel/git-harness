"""Optional exact activation ownership; no native protocols or admission authority.

The adapter owns invocation provenance, independent responder verification and
monotonic native state. Core validates exact challenged tuples and durable CAS.
Unsupported adapters keep the process ownership contract in session.py.
"""

from __future__ import annotations

import json
import math
import os
import stat
import subprocess
import sys
import time
import uuid
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol, runtime_checkable

from .errors import ExitCode, GitHarnessError
from .processes import ProcessIdentity

MAX_FILE = 1024 * 1024


class ActivationState(StrEnum):
    CURRENT = "current"
    REVOKED = "revoked"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ActivationKey:
    target: str
    launch_directory: str
    harness: str
    session_id: str
    boot: str
    namespace: str
    process: ProcessIdentity
    token: str


@dataclass(frozen=True)
class ResponderIdentity:
    process: ProcessIdentity
    boot: str
    namespace: str
    identity: str


@dataclass(frozen=True)
class ActivationInvocation:
    key: ActivationKey
    responder: ResponderIdentity
    invocation_id: str


@dataclass(frozen=True)
class BoundOwner:
    key: ActivationKey
    agent_id: str
    runtime_id: str


@dataclass(frozen=True)
class Enrollment:
    transaction_id: str
    owner: BoundOwner
    responder: ResponderIdentity


@dataclass(frozen=True)
class InvocationRequest:
    invocation: ActivationInvocation
    challenge: str
    timeout: float


@dataclass(frozen=True)
class InvocationResult:
    invocation: ActivationInvocation | None = None
    challenge: str = ""
    verified: bool = False


@dataclass(frozen=True)
class EnrollmentRequest:
    enrollment: Enrollment
    challenge: str
    timeout: float


@dataclass(frozen=True)
class VerifyResult:
    state: ActivationState = ActivationState.UNKNOWN
    enrollment: Enrollment | None = None
    challenge: str = ""


@runtime_checkable
class ActivationHarness(Protocol):
    def authorize_activation(self, request: InvocationRequest) -> InvocationResult: ...
    def enroll_activation(self, request: EnrollmentRequest) -> VerifyResult: ...
    def verify_activation(self, request: EnrollmentRequest) -> VerifyResult: ...


class Budget:
    def __init__(self, timeout: float):
        if type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout < 0:
            raise uncertain("invalid activation time budget")
        self.deadline = time.monotonic() + timeout

    def remaining(self) -> float:
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise uncertain("activation operation exceeded its total time budget")
        return remaining


def uncertain(message: str) -> GitHarnessError:
    return GitHarnessError("uncertain_owner", message, ExitCode.UNCERTAIN)


def conflict(message: str) -> GitHarnessError:
    return GitHarnessError("owner_changed", message, ExitCode.CONFLICT)


def namespace() -> str:
    if sys.platform.startswith("linux"):
        return f"pid-namespace-v1:{os.stat('/proc/self/ns/pid').st_ino}"
    if sys.platform == "darwin":
        return "host-process-namespace-v1"
    raise uncertain("local process namespace is unsupported")


def supported(adapter) -> bool:
    return getattr(getattr(adapter, "capabilities", None), "activation_ownership", False) is True


def _text(value) -> str:
    if not isinstance(value, str) or not value.strip() or "\0" in value or len(value) > 8192:
        raise ValueError("invalid bounded activation field")
    return value


def _shape(value, fields):
    if not isinstance(value, dict) or set(value) != set(fields):
        raise ValueError("invalid activation schema")


def _process(value):
    _shape(value, {"pid", "created_at"})
    process = ProcessIdentity(**value)
    if (
        type(process.pid) is not int
        or process.pid <= 0
        or type(process.created_at) not in (int, float)
        or not math.isfinite(process.created_at)
        or process.created_at <= 0
    ):
        raise ValueError("invalid process identity")
    return process


def _key(value):
    from .session import valid_boot_proof

    _shape(
        value,
        {
            "target",
            "launch_directory",
            "harness",
            "session_id",
            "boot",
            "namespace",
            "process",
            "token",
        },
    )
    for key in set(value) - {"process"}:
        _text(value[key])
    if not valid_boot_proof(value["boot"]):
        raise ValueError("invalid activation boot")
    for key in ("target", "launch_directory"):
        if not Path(value[key]).is_absolute() or str(Path(value[key]).resolve()) != value[key]:
            raise ValueError("noncanonical activation target")
    return ActivationKey(**{**value, "process": _process(value["process"])})


def _responder(value):
    from .session import valid_boot_proof

    _shape(value, {"process", "boot", "namespace", "identity"})
    for key in ("boot", "namespace", "identity"):
        _text(value[key])
    if not valid_boot_proof(value["boot"]):
        raise ValueError("invalid responder boot")
    return ResponderIdentity(**{**value, "process": _process(value["process"])})


def enrollment_from_record(value) -> Enrollment:
    _shape(value, {"transaction_id", "owner", "responder"})
    _text(value["transaction_id"])
    if str(uuid.UUID(value["transaction_id"])) != value["transaction_id"]:
        raise ValueError("invalid transaction ID")
    owner = value["owner"]
    _shape(owner, {"key", "agent_id", "runtime_id"})
    bound = BoundOwner(_key(owner["key"]), _text(owner["agent_id"]), _text(owner["runtime_id"]))
    responder = _responder(value["responder"])
    if (responder.process, responder.boot, responder.namespace) != (
        bound.key.process,
        bound.key.boot,
        bound.key.namespace,
    ):
        raise ValueError("responder is not the exact native process")
    return Enrollment(value["transaction_id"], bound, responder)


def invocation_from_record(value) -> ActivationInvocation:
    _shape(value, {"key", "responder", "invocation_id"})
    invocation = ActivationInvocation(
        _key(value["key"]), _responder(value["responder"]), _text(value["invocation_id"])
    )
    # Reuse the exact responder/process binding validation.
    enrollment_from_record(
        asdict(
            Enrollment(
                "00000000-0000-4000-8000-000000000001",
                BoundOwner(invocation.key, "validation", "validation"),
                invocation.responder,
            )
        )
    )
    return invocation


def private_runtime(target) -> None:
    """Refuse unsafe existing runtime paths; never chmod user configuration."""
    path = target.runtime_directory
    if not path.exists() and not path.is_symlink():
        return
    try:
        info = path.lstat()
        if (
            not stat.S_ISDIR(info.st_mode)
            or path.is_symlink()
            or (
                os.name != "nt"
                and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077)
            )
        ):
            raise ValueError
    except (OSError, ValueError) as error:
        raise uncertain("activation runtime directory is not private and owned") from error


def _private_read(path: Path, *, private: bool | None = True) -> dict:
    """Bound one regular-file descriptor before parsing.

    None preserves legacy plain-map permissions while enforcing privacy for a
    versioned ownership envelope. Nonblocking open rejects FIFOs without waiting
    for a writer; fstat validates the opened object, not a racy path precheck.
    """
    from .session import _object

    descriptor = os.open(
        path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    )
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE:
            raise ValueError("activation data must be a bounded regular file")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            raw = stream.read(MAX_FILE + 1)
        if len(raw) > MAX_FILE:
            raise ValueError("activation file exceeded its size limit")
        try:
            value = json.loads(
                raw.decode("utf-8"),
                object_pairs_hook=_object,
                parse_constant=lambda value: (_ for _ in ()).throw(ValueError("nonfinite JSON")),
            )
        except RecursionError as error:
            raise ValueError("activation JSON nesting exceeds parser limits") from error
        if not isinstance(value, dict):
            raise ValueError("activation file must be an object")
        needs_private = private is True or (
            private is None and ("version" in value or "entries" in value)
        )
        if (
            needs_private
            and os.name != "nt"
            and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077)
        ):
            raise ValueError("activation data must be private and owned")
        return value
    finally:
        os.close(descriptor)


def _sync_directory(path: Path) -> None:
    from .history import _fsync_directory

    _fsync_directory(path)


def _write(path: Path, value: dict) -> None:
    from .session import _bytes, atomic_json

    if len(_bytes(value)) > MAX_FILE:
        raise uncertain("activation file capacity exceeded")
    atomic_json(path, value)
    _sync_directory(path.parent)


def intent_path(target) -> Path:
    return target.runtime_directory / "activation-intent.json"


def require_settled(target) -> None:
    """Unresolved enrollment is never evidence permitting a new native writer."""
    path = intent_path(target)
    if path.exists() or path.is_symlink():
        raise uncertain(
            "activation enrollment must be reconciled before native launch or materialization"
        )


def entry_enrollment(target, data, entry) -> Enrollment | None:
    if entry is None or "activation" not in entry:
        return None
    try:
        from .session import _digest

        private_runtime(target)
        _shape(
            {key: value for key, value in entry.items() if key != "native_contexts"},
            {"boot", "owner", "activation"},
        )
        _shape(entry["activation"], {"version", "enrollment"})
        if type(entry["activation"]["version"]) is not int or entry["activation"]["version"] != 1:
            raise ValueError("unsupported activation proof version")
        enrollment = enrollment_from_record(entry["activation"]["enrollment"])
        key, owner = enrollment.owner.key, enrollment.owner
        if (
            key.target != str(target.path)
            or key.launch_directory != str(target.launch_directory)
            or key.harness != data["harness"]
            or key.session_id != data[data["harness"]]["session_id"]
            or owner.agent_id != data["agent_id"]
            or entry["boot"] != key.boot
            or entry["owner"] != asdict(runtime_owner(enrollment))
        ):
            raise ValueError("proof does not bind exact descriptor")
        _digest(entry)  # Ensure canonical digest is defined for the validated entry.
        return enrollment
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        raise uncertain("activation ownership proof is malformed or mismatched") from error


def runtime_owner(enrollment):
    from .session import RuntimeOwner

    return RuntimeOwner(
        enrollment.owner.agent_id, enrollment.owner.key.process, enrollment.owner.runtime_id
    )


def captured_enrollment(target, data, entry):
    """Validate this descriptor's captured context, independent of reference spelling."""
    from .session import Target

    if entry is None or "activation" not in entry:
        return None
    try:
        enrolled = enrollment_from_record(entry["activation"]["enrollment"])
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        raise uncertain("activation ownership proof is malformed or mismatched") from error
    captured = Target(target.path, Path(enrolled.owner.key.launch_directory))
    return entry_enrollment(captured, data, entry)


def read_pair(target):
    from .session import _digest, _proofs, read_registration

    data = read_registration(target) if target.path.exists() else None
    entry = _proofs(target).get(_digest(data)) if data is not None else None
    if entry is not None:
        captured_enrollment(target, data, entry)
    return data, entry


def predecessor_enrollment(target, data, entry, *, require_verified_legacy=False, session=None):
    """Retained identity can flag lost proof, never reconstruct current authority."""
    from .session import owner_from_entry

    if data is None:
        return None
    enrolled = captured_enrollment(target, data, entry)
    if enrolled is not None:
        return enrolled
    if any(value.owner.agent_id == data["agent_id"] for value in known_enrollments(target)):
        raise uncertain("registered activation binding is missing; legacy fallback is forbidden")
    if require_verified_legacy:
        owner, alive = owner_from_entry(data, entry)
        if owner is None or alive is None:
            from .session import _launch_handoff, portable_predecessor

            if (
                session is not None
                and portable_predecessor(target, data)
                and _launch_handoff(target, data, session)
            ):
                return None
            raise uncertain("predecessor ownership cannot be verified for activation enrollment")
    return None


def binding(target, data) -> Enrollment | None:
    from .session import _digest, _proofs

    return predecessor_enrollment(target, data, _proofs(target).get(_digest(data)))


def verify(adapter, enrollment: Enrollment, budget: Budget, *, enroll=False) -> ActivationState:
    from .session import local_boot, process_alive

    try:
        if (
            enrollment_from_record(asdict(enrollment)) != enrollment
            or enrollment.owner.key.boot != local_boot()
            or enrollment.owner.key.namespace != namespace()
            or process_alive(enrollment.owner.key.process) is not True
        ):
            return ActivationState.UNKNOWN
    except (OSError, ValueError, TypeError, AttributeError, GitHarnessError):
        return ActivationState.UNKNOWN
    if (
        not supported(adapter)
        or not isinstance(adapter, ActivationHarness)
        or getattr(adapter, "name", None) != enrollment.owner.key.harness
    ):
        return ActivationState.UNKNOWN
    request = EnrollmentRequest(enrollment, uuid.uuid4().hex, budget.remaining())
    try:
        result = (adapter.enroll_activation if enroll else adapter.verify_activation)(request)
        budget.remaining()
    except (OSError, ValueError, TypeError, subprocess.SubprocessError, GitHarnessError):
        return ActivationState.UNKNOWN
    try:
        if (
            not isinstance(result, VerifyResult)
            or enrollment_from_record(asdict(result.enrollment)) != enrollment
        ):
            return ActivationState.UNKNOWN
    except (ValueError, TypeError, KeyError, AttributeError):
        return ActivationState.UNKNOWN
    if (
        not isinstance(result, VerifyResult)
        or result.enrollment != enrollment
        or result.challenge != request.challenge
        or not isinstance(result.state, ActivationState)
    ):
        return ActivationState.UNKNOWN
    try:
        budget.remaining()
    except GitHarnessError:
        return ActivationState.UNKNOWN
    return result.state


def require_current(target, data, adapter, timeout):
    enrollment = binding(target, data)
    if enrollment is None and supported(adapter):
        raise uncertain("required activation binding is missing")
    if (
        enrollment is not None
        and verify(adapter, enrollment, Budget(timeout)) != ActivationState.CURRENT
    ):
        raise uncertain("exact activation is not verified current")
    return enrollment


def _authorize(target, session, adapter, budget):
    private_runtime(target)
    from .session import local_boot, process_alive

    if (
        not supported(adapter)
        or not isinstance(adapter, ActivationHarness)
        or session.invocation is None
    ):
        raise GitHarnessError(
            "unsupported", "verified native activation invocation is required", ExitCode.UNSUPPORTED
        )
    try:
        invocation = invocation_from_record(asdict(session.invocation))
    except (ValueError, TypeError, AttributeError, KeyError) as error:
        raise uncertain("native activation invocation is malformed") from error
    key = invocation.key
    if (
        key.target != str(target.path)
        or key.launch_directory != str(target.launch_directory)
        or key.harness != session.harness
        or adapter.name != session.harness
        or key.session_id != session.session_id
        or key.boot != local_boot()
        or key.namespace != namespace()
        or session.owner is None
        or key.process != session.owner.process
        or process_alive(key.process) is not True
    ):
        raise uncertain("native activation invocation does not match fixed local target")
    request = InvocationRequest(invocation, uuid.uuid4().hex, budget.remaining())
    try:
        result = adapter.authorize_activation(request)
        budget.remaining()
    except (OSError, ValueError, TypeError, subprocess.SubprocessError) as error:
        raise uncertain("native invocation provenance cannot be verified") from error
    try:
        if (
            not isinstance(result, InvocationResult)
            or invocation_from_record(asdict(result.invocation)) != invocation
        ):
            raise ValueError
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        raise uncertain("native invocation acknowledgment binding is malformed") from error
    if (
        not isinstance(result, InvocationResult)
        or result.verified is not True
        or result.invocation != invocation
        or result.challenge != request.challenge
    ):
        raise uncertain("native invocation provenance or responder is unverified")
    return invocation


def known_enrollments(target) -> tuple[Enrollment, ...]:
    path = target.runtime_directory / "owners.json"
    if not path.exists():
        return ()
    try:
        raw = _private_read(path, private=None)
        if "version" not in raw:
            return ()
        if (
            set(raw) != {"version", "entries", "enrollments"}
            or raw["version"] != 1
            or type(raw["version"]) is not int
            or not isinstance(raw["enrollments"], list)
        ):
            raise ValueError
        entries = tuple(enrollment_from_record(value) for value in raw["enrollments"])
        if len({entry.transaction_id for entry in entries}) != len(entries) or any(
            entry.owner.key.target != str(target.path) for entry in entries
        ):
            raise ValueError
        return entries
    except (OSError, ValueError, TypeError, KeyError) as error:
        raise uncertain("retained enrollment identities are unverified") from error


def _proof_payload(target, entries, enrollment):
    from .session import _bytes

    ledger = list(known_enrollments(target))
    matches = [value for value in ledger if value.transaction_id == enrollment.transaction_id]
    if matches and matches != [enrollment]:
        raise conflict("enrollment ledger transaction differs")
    if not matches:
        ledger.append(enrollment)
    value = {"version": 1, "entries": entries, "enrollments": [asdict(item) for item in ledger]}
    if len(_bytes(value)) > MAX_FILE:
        raise uncertain("activation ownership capacity exceeded")
    return value


def _write_proofs(target, entries, enrollment):
    _write(target.runtime_directory / "owners.json", _proof_payload(target, entries, enrollment))


def _pair_equal(left, right):
    from .session import _digest

    return all(
        a == b and (a is None or _digest(a) == _digest(b)) for a, b in zip(left, right, strict=True)
    )


def _read_intent(target):
    from .session import _digest, validate_registration

    path = intent_path(target)
    if not path.exists() and not path.is_symlink():
        return None
    try:
        value = _private_read(path)
        _shape(
            value,
            {
                "version",
                "phase",
                "target",
                "launch_directory",
                "invocation",
                "enrollment",
                "predecessor",
                "predecessor_proof",
                "descriptor",
                "proof",
                "predecessor_digest",
                "predecessor_proof_digest",
                "descriptor_digest",
                "proof_digest",
            },
        )
        if (
            type(value["version"]) is not int
            or value["version"] != 1
            or value["phase"] not in ("pending", "committed", "aborted")
            or value["target"] != str(target.path)
            or value["launch_directory"] != str(target.launch_directory)
        ):
            raise ValueError
        invocation = invocation_from_record(value["invocation"])
        enrollment = enrollment_from_record(value["enrollment"])
        if invocation.key != enrollment.owner.key or invocation.responder != enrollment.responder:
            raise ValueError
        validate_registration(value["descriptor"])
        if value["predecessor"] is not None:
            validate_registration(value["predecessor"])
            captured_enrollment(target, value["predecessor"], value["predecessor_proof"])
        if entry_enrollment(target, value["descriptor"], value["proof"]) != enrollment:
            raise ValueError
        for field in ("predecessor", "predecessor_proof", "descriptor", "proof"):
            expected = _digest(value[field]) if value[field] is not None else None
            if value[field + "_digest"] != expected:
                raise ValueError
        return value
    except (OSError, ValueError, TypeError, KeyError, GitHarnessError) as error:
        raise uncertain(
            "activation intent is incomplete, foreign or malformed; retained"
        ) from error


def _position(target, intent):
    from .session import _digest, _proofs

    current_intent = _read_intent(target)
    if current_intent is None or not _pair_equal((current_intent, None), (intent, None)):
        raise conflict("activation intent changed during its transaction")
    pair = read_pair(target)
    if _pair_equal(pair, (intent["descriptor"], intent["proof"])):
        return "successor"
    if not _pair_equal(pair, (intent["predecessor"], intent["predecessor_proof"])):
        raise conflict("activation intent descriptor or exact owner entry CAS failed")
    staged = _proofs(target).get(_digest(intent["descriptor"]))
    if staged is not None and not _pair_equal((None, staged), (None, intent["proof"])):
        raise conflict("activation intent staged successor proof differs")
    return "predecessor"


def _retire_committed(target, intent):
    if _position(target, intent) != "successor":
        raise conflict("committed activation successor changed")
    if intent["phase"] != "committed":
        intent = {**intent, "phase": "committed"}
        _write(intent_path(target), intent)
    if _position(target, intent) != "successor":
        raise conflict("committed activation changed before intent retirement")
    intent_path(target).unlink()
    _sync_directory(target.runtime_directory)
    return intent["descriptor"]


def _abort(target, intent):
    from .session import _digest, _proofs

    if _position(target, intent) != "predecessor":
        raise conflict("uncommitted abort requires exact predecessor")
    if intent["phase"] != "aborted":
        intent = {**intent, "phase": "aborted"}
        _write(intent_path(target), intent)
    if _position(target, intent) != "predecessor":
        raise conflict("activation predecessor changed before abort")
    proofs = _proofs(target)
    proofs.pop(_digest(intent["descriptor"]), None)
    # Retain former writer and retired token/label identity, not an owner proof.
    _write_proofs(target, proofs, enrollment_from_record(intent["enrollment"]))
    if _position(target, intent) != "predecessor":
        raise conflict("activation predecessor changed before abort retirement")
    intent_path(target).unlink()
    _sync_directory(target.runtime_directory)
    return None


def _old_guard(target, session, adapter, adapters, budget, previous, entry, agent_id=None):
    from .session import _prepare_registration, process_alive, registered_owner

    old = predecessor_enrollment(
        target, previous, entry, require_verified_legacy=True, session=session
    )
    revoked = False
    if old is not None:
        if session.invocation.key == old.owner.key:
            raise conflict("existing activation is not a new enrollment")
        old_owner, alive = registered_owner(target, previous)
        if alive is not False:
            # Only same verified OS process, namespace and boot can supersede live ownership.
            new_key, old_key = session.invocation.key, old.owner.key
            if (
                old_owner is None
                or alive is not True
                or session.invocation.responder != old.responder
                or (new_key.process, new_key.boot, new_key.namespace, new_key.harness)
                != (old_key.process, old_key.boot, old_key.namespace, old_key.harness)
            ):
                raise conflict("different live or uncertain process cannot be superseded")
            old_adapter = (adapters or {}).get(old_key.harness, adapter)
            if verify(old_adapter, old, budget) != ActivationState.REVOKED:
                raise conflict("exact predecessor activation is not positively revoked")
            revoked = True
    if revoked:
        from .processes import read_workers

        for kind in ("watchers", "timers"):
            for worker in read_workers(target, kind):
                if worker["status"] != "stale":
                    # Includes unknown records, which cannot safely identify their generation.
                    raise conflict("predecessor has live or uncertain trigger records")
    if session.owner is None or process_alive(session.owner.process) is not True:
        raise uncertain("new native process became unverified")
    return _prepare_registration(
        target,
        session,
        adapter,
        budget.remaining(),
        adapters=adapters,
        revoked_replacement=revoked,
        agent_id=agent_id,
    )[0]


def _publish(target, intent, adapter, budget, *, invocation=None, session=None, adapters=None):
    from .session import _digest, _proofs, process_alive

    position = _position(target, intent)
    if position == "successor":
        if intent["phase"] == "aborted":
            raise conflict("aborted intent has a committed successor")
        return _retire_committed(target, intent)
    if intent["phase"] == "committed":
        raise conflict("committed intent lost its exact successor")
    enrollment = enrollment_from_record(intent["enrollment"])
    if intent["phase"] == "aborted":
        return _abort(target, intent)
    if process_alive(enrollment.owner.key.process) is False:
        return _abort(target, intent)
    if invocation is None:
        state = verify(adapter, enrollment, budget)
        if state == ActivationState.REVOKED:
            return _abort(target, intent)
        if state != ActivationState.CURRENT:
            raise uncertain("uncommitted recovery enrollment is unknown; intent retained")
    from dataclasses import replace

    from .session import native_session

    if invocation is not None and (invocation.key, invocation.responder) != (
        enrollment.owner.key,
        enrollment.responder,
    ):
        raise conflict("pending activation belongs to another exact tuple")
    guarded_session = replace(
        session
        if session is not None
        else native_session(target, intent["descriptor"], enrollment=enrollment),
        owner=runtime_owner(enrollment),
        invocation=invocation or invocation_from_record(intent["invocation"]),
    )
    candidate = _old_guard(
        target,
        guarded_session,
        adapter,
        adapters,
        budget,
        intent["predecessor"],
        intent["predecessor_proof"],
        enrollment.owner.agent_id,
    )
    if candidate != intent["descriptor"]:
        raise conflict("pending activation descriptor or endpoints changed")
    if invocation is not None:
        if _position(target, intent) != "predecessor":
            raise conflict("enrollment predecessor changed before native request")
        acknowledgment = verify(adapter, enrollment, budget, enroll=True)
        if acknowledgment == ActivationState.REVOKED:
            return _abort(target, intent)
        if acknowledgment != ActivationState.CURRENT:
            raise uncertain("enrollment acknowledgment is uncertain; intent retained")
    state = verify(adapter, enrollment, budget)
    if state == ActivationState.REVOKED:
        return _abort(target, intent)
    if state != ActivationState.CURRENT:
        raise uncertain("activation enrollment is unknown; intent retained")
    if process_alive(enrollment.owner.key.process) is not True:
        raise uncertain("native process became unverified before publication")
    if _position(target, intent) != "predecessor":
        raise conflict("activation predecessor changed after enrollment")
    proofs = _proofs(target)
    proofs[_digest(intent["descriptor"])] = intent["proof"]
    _write_proofs(target, proofs, enrollment)
    # Fresh native observation after proof staging, immediately before descriptor publication.
    if verify(adapter, enrollment, budget) != ActivationState.CURRENT:
        raise uncertain("activation changed before descriptor publication; intent retained")
    if _position(target, intent) != "predecessor":
        raise conflict("activation predecessor changed before publication")
    budget.remaining()
    _write(target.path, intent["descriptor"])
    return _retire_committed(target, intent)


def register_locked(target, session, adapter, budget, *, adapters=None):
    from dataclasses import replace

    from .session import _digest, _proofs, local_boot

    invocation = _authorize(target, session, adapter, budget)
    previous, entry = read_pair(target)
    intent = _read_intent(target)
    if intent is not None:
        enrollment = enrollment_from_record(intent["enrollment"])
        if (invocation.key, invocation.responder) != (enrollment.owner.key, enrollment.responder):
            raise conflict("another activation has a pending enrollment intent")
        committed = _publish(
            target,
            intent,
            adapter,
            budget,
            invocation=invocation,
            session=session,
            adapters=adapters,
        )
        if committed is None:
            raise conflict("activation enrollment was retired; new activation required")
        return committed, enrollment
    existing = predecessor_enrollment(
        target, previous, entry, require_verified_legacy=True, session=session
    )
    if existing is not None and existing.owner.key == invocation.key:
        if (
            existing.responder != invocation.responder
            or verify(adapter, existing, budget) != ActivationState.CURRENT
        ):
            raise uncertain("repeated initialization has no exact current enrollment")
        if not _pair_equal(read_pair(target), (previous, entry)):
            raise conflict("repeated activation descriptor changed")
        return previous, existing
    ledger = known_enrollments(target)
    if any(
        item.owner.key.token == invocation.key.token
        and (
            item.owner.key.process,
            item.owner.key.boot,
            item.owner.key.namespace,
            item.owner.key.harness,
        )
        == (
            invocation.key.process,
            invocation.key.boot,
            invocation.key.namespace,
            invocation.key.harness,
        )
        for item in ledger
    ):
        raise conflict("activation token was already enrolled or retired")
    # Core, never discovery, assigns final runtime identity and label under this lock.
    session = replace(session, owner=replace(session.owner, runtime_id=uuid.uuid4().hex))
    data = _old_guard(target, session, adapter, adapters, budget, previous, entry)
    used_labels = {item.owner.agent_id for item in ledger}
    if previous is not None:
        used_labels.add(previous["agent_id"])
    from .session import _new_id

    for _ in range(100):
        if data["agent_id"] not in used_labels:
            break
        data["agent_id"] = _new_id(data["agent_id"])
    else:
        raise uncertain("no fresh activation label is available")
    enrollment = Enrollment(
        str(uuid.uuid4()),
        BoundOwner(invocation.key, data["agent_id"], session.owner.runtime_id),
        invocation.responder,
    )
    proof = {
        "boot": local_boot(),
        "owner": asdict(runtime_owner(enrollment)),
        "activation": {"version": 1, "enrollment": asdict(enrollment)},
    }
    from .session import _capture_native_contexts

    proof = _capture_native_contexts(target, previous, entry, data, session, proof)
    _proof_payload(target, {**_proofs(target), _digest(data): proof}, enrollment)
    intent = {
        "version": 1,
        "phase": "pending",
        "target": str(target.path),
        "launch_directory": str(target.launch_directory),
        "invocation": asdict(invocation),
        "enrollment": asdict(enrollment),
        "predecessor": previous,
        "predecessor_proof": entry,
        "descriptor": data,
        "proof": proof,
    }
    for field in ("predecessor", "predecessor_proof", "descriptor", "proof"):
        intent[field + "_digest"] = _digest(intent[field]) if intent[field] is not None else None
    if _read_intent(target) is not None or not _pair_equal(read_pair(target), (previous, entry)):
        raise conflict("registration predecessor or intent changed before intent publication")
    _write(intent_path(target), intent)
    committed = _publish(
        target, intent, adapter, budget, invocation=invocation, session=session, adapters=adapters
    )
    if committed is None:
        raise conflict("activation enrollment retired before publication")
    return committed, enrollment


def recover(target, adapters, timeout):
    """Mutation recovery of one exact intent; never initiates a new enrollment."""
    from .session import mutation_lock

    budget = Budget(timeout)
    private_runtime(target)
    with mutation_lock(target, budget.remaining()):
        intent = _read_intent(target)
        if intent is None:
            return None
        enrollment = enrollment_from_record(intent["enrollment"])
        adapter = adapters.get(enrollment.owner.key.harness)
        return _publish(target, intent, adapter, budget)
