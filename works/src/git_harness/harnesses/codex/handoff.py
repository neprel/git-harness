"""One register-operation successor check, never ordinary availability or ownership.

The resumed local writer already exists when Core probes its dead predecessor.
Attribute only that exact incoming writer, keeping Core's handoff/CAS unchanged.
"""

from dataclasses import replace
from pathlib import Path

import psutil

from ...activation import Budget
from ...errors import GitHarnessError
from ...session import (
    _capture_launch_intent,
    _digest,
    _launch_handoff,
    _native_contexts,
    _proofs,
    local_boot,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
    valid_boot_proof,
)
from ..base import Activity, ProbeResult
from . import api, owned, read_context, storage
from .runtime import OwnedAdapter, writer_active


class RegistrationAdapter(OwnedAdapter):
    def __init__(self, target, candidate, startup_budget):
        self.target, self.candidate, self.startup_budget = target, candidate, startup_budget

    def _previous(self, native):
        data = read_registration(self.target)
        proof = _proofs(self.target).get(_digest(data))
        slot = _native_contexts(self.target, data, proof).get("codex")
        owner, alive = registered_owner(self.target, data)
        if proof is None or slot is None or alive is not False:
            raise api.APIError("Codex predecessor has no exact ended-instance proof")
        if owner is None:
            # Valid different-boot data identifies an ended OS instance, never
            # current authority. Do not inspect its historical PID/birth: those
            # raw numbers can identify an unrelated current-boot process.
            if (
                native.owner is not None
                or not valid_boot_proof(proof["boot"])
                or proof["boot"] == local_boot()
            ):
                raise api.APIError("Codex historical predecessor boot is unverified")
        elif (
            owner != native.owner
            or owner.process == self.candidate.owner.process
            or process_alive(owner.process) is not False
        ):
            raise api.APIError("Codex predecessor process is not positively ended")
        if (
            proof["owner"]["runtime_id"] != "codex:" + native.session_id
            or replace(native_session(self.target, data, owner), history_path=None)
            != replace(native, history_path=None)
            or not _launch_handoff(self.target, data, self.candidate)
        ):
            raise api.APIError("Codex predecessor has no exact ended-owner run handoff")
        # Freeze existing historical data, not a new token. A changed owner/slot
        # must refuse even when public descriptor and (None, False) stay equal.
        return data, (proof["boot"], proof["owner"], slot)

    def probe(self, request):
        native, candidate = request.session, self.candidate
        if (native.harness, native.session_id) != (candidate.harness, candidate.session_id):
            return super().probe(request)
        try:
            budget = Budget(min(request.timeout, self.startup_budget.remaining()))
            if (
                candidate.harness != "codex"
                or candidate.owner is None
                or candidate.owner.agent_id
                or candidate.owner.runtime_id != "codex:" + candidate.session_id
                or candidate.enrollment is not None
                or native.enrollment is not None
                or candidate.history_context is None
                or native.history_context != candidate.history_context
                or native.launch_directory.resolve() != candidate.launch_directory.resolve()
            ):
                raise api.APIError("Codex successor differs from the captured predecessor")
            home = read_context.home(candidate)
            if read_context.home(native) != home:
                raise api.APIError("Codex successor native home differs")
            before, ended = self._previous(native)
            intent = _capture_launch_intent(self.target, before, candidate)
            if intent is None:
                raise api.APIError("Codex successor has no exact Core launch intent")
            endpoint = Path(candidate.endpoints["socket"])
            owned.server(
                candidate.owner.process,
                endpoint,
                candidate.launch_directory,
                home,
                budget,
                selected=self.target.path,
            )
            captured = owned.endpoint_identity(endpoint)
            with api.Client(endpoint, candidate.owner.process, home, budget.remaining()) as client:
                row = owned.root(client, candidate.launch_directory, candidate.session_id)
                if row is None or row.path is None or candidate.history_path is None:
                    raise api.APIError("Codex successor local root is unavailable")
                path = storage._rollout_path(home, row.path)
                if path.resolve() != candidate.history_path.resolve():
                    raise api.APIError("Codex successor local rollout differs")
                if not writer_active(candidate, budget, expected_process=candidate.owner.process):
                    raise api.APIError("Codex successor does not own the current native SID flock")
                after = owned.root(client, candidate.launch_directory, candidate.session_id)
                if after is None or after.path != row.path:
                    raise api.APIError("Codex successor root changed")
                owned.server(
                    candidate.owner.process,
                    endpoint,
                    candidate.launch_directory,
                    home,
                    budget,
                    selected=self.target.path,
                )
                if owned.endpoint_identity(endpoint) != captured:
                    raise api.APIError("Codex successor endpoint changed")
            if self._previous(native) != (before, ended) or not _launch_handoff(
                self.target, before, candidate, expected=intent
            ):
                raise api.APIError("Codex predecessor or Core handoff changed")
            budget.remaining()
            return ProbeResult(
                False,
                Activity.OFFLINE,
                "exact predecessor exited; verified successor owns its native writer",
            )
        except (
            api.APIError,
            GitHarnessError,
            OSError,
            ValueError,
            RuntimeError,
            KeyError,
            psutil.Error,
        ):
            return ProbeResult(None, Activity.UNKNOWN, "Codex successor handoff is unverified")
