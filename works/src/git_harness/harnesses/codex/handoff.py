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
    _launch_handoff,
    native_session,
    process_alive,
    read_registration,
    registered_owner,
)
from ..base import Activity, ProbeResult
from . import api, owned, read_context, storage
from .runtime import OwnedAdapter, writer_active


class RegistrationAdapter(OwnedAdapter):
    def __init__(self, target, candidate, startup_budget):
        self.target, self.candidate, self.startup_budget = target, candidate, startup_budget

    def _previous(self, native):
        data = read_registration(self.target)
        owner, alive = registered_owner(self.target, data)
        if (
            owner is None
            or owner != native.owner
            or alive is not False
            or replace(native_session(self.target, data, owner), history_path=None)
            != replace(native, history_path=None)
            or not _launch_handoff(self.target, data, self.candidate)
        ):
            raise api.APIError("Codex predecessor has no exact dead-owner run handoff")
        return data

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
                or native.owner is None
                or native.owner.process == candidate.owner.process
                or process_alive(native.owner.process) is not False
                or candidate.history_context is None
                or native.history_context != candidate.history_context
                or native.launch_directory.resolve() != candidate.launch_directory.resolve()
            ):
                raise api.APIError("Codex successor differs from the captured predecessor")
            home = read_context.home(candidate)
            if read_context.home(native) != home:
                raise api.APIError("Codex successor native home differs")
            before = self._previous(native)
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
            if self._previous(native) != before or not _launch_handoff(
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
