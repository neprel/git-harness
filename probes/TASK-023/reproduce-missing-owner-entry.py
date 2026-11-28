"""Neutral stateful adapter only: missing entry must not erase an alive predecessor."""
import json
import os
import tempfile
import uuid
import sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

import psutil
from git_harness import activation, session
from git_harness.activation import ActivationInvocation, ActivationKey, ResponderIdentity, ActivationState
from git_harness.harnesses.base import Activity, ProbeResult
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, Target
from tests.support.activation_harness import ActivationHarness

with tempfile.TemporaryDirectory(prefix="review-missing-entry-") as directory:
    root = Path(directory).resolve()
    target = Target(root / "agent.json", root)
    adapter = ActivationHarness()
    process = ProcessIdentity(os.getpid(), psutil.Process().create_time())
    def native(sid):
        key = ActivationKey(str(target.path), str(root), adapter.name, sid, session.local_boot(), activation.namespace(), process, uuid.uuid4().hex)
        invocation = ActivationInvocation(key, ResponderIdentity(process, key.boot, key.namespace, "same-trusted-test-responder"), uuid.uuid4().hex)
        adapter.add(invocation)
        return NativeSession(adapter.name, sid, root, owner=RuntimeOwner("", process, "placeholder"), invocation=invocation)
    old = native("A")
    before = session.register(target, old, adapter, 1, adapters={adapter.name: adapter})
    enrolled = activation.binding(target, before)
    adapter.states[old.invocation.key] = ActivationState.UNKNOWN
    adapter.probe = lambda request: ProbeResult(False, Activity.OFFLINE, "logical backend offline is not view revocation")
    current = native("B")
    try:
        session.register(target, current, adapter, 1, adapters={adapter.name: adapter})
    except Exception as error:
        control = str(error)
    else:
        raise AssertionError("intact predecessor control unexpectedly replaced")
    path = target.runtime_directory / "owners.json"
    data = json.loads(path.read_text())
    data["entries"].pop(session._digest(before))
    session.atomic_json(path, data)
    assert activation.known_enrollments(target) == (enrolled,)
    assert session.process_alive(process) is True
    try:
        result = session.register(target, current, adapter, 1, adapters={adapter.name: adapter})
    except Exception as error:
        print(json.dumps({"replacement_refused": True, "error": str(error), "descriptor_unchanged": session.read_registration(target) == before}))
    else:
        print(json.dumps({"intact_entry_control_refused": control, "replacement_succeeded": True, "old_process_alive": session.process_alive(process), "old_activation": str(adapter.states[old.invocation.key]), "old_enrollment_retained_in_ledger": asdict(enrolled) in json.loads(path.read_text())["enrollments"], "previous_sid": before[adapter.name]["session_id"], "new_sid": result[adapter.name]["session_id"], "new_label": result["agent_id"] != before["agent_id"]}, indent=2))
