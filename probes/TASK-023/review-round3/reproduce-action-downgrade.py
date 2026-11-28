"""Neutral state-loss action checks; no native client or inference."""
import json, os, subprocess, sys, tempfile, uuid
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import psutil
from git_harness import activation as a, session as s
from git_harness.processes import ProcessIdentity, WorkerSpec, worker, read_workers
from git_harness.delivery import deliver
from tests.support.activation_harness import ActivationHarness

child = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(60)"])
try:
    with tempfile.TemporaryDirectory(prefix="review-action-loss-") as d:
        root = Path(d).resolve()
        target = s.Target(root / "agent.json", root)
        adapter = ActivationHarness()
        process = ProcessIdentity(child.pid, psutil.Process(child.pid).create_time())
        key = a.ActivationKey(str(target.path), str(root), "fake", "A", s.local_boot(), a.namespace(), process, uuid.uuid4().hex)
        invocation = a.ActivationInvocation(key, a.ResponderIdentity(process, key.boot, key.namespace, "trusted-neutral-responder"), uuid.uuid4().hex)
        adapter.add(invocation)
        native = s.NativeSession("fake", "A", root, owner=s.RuntimeOwner("", process, "placeholder"), invocation=invocation)
        data = s.register(target, native, adapter, 1, adapters={"fake": adapter})
        adapter.states[key] = a.ActivationState.UNKNOWN
        path = target.runtime_directory / "owners.json"
        raw = json.loads(path.read_text())
        entry = raw["entries"][s._digest(data)]
        legacy = {k: v for k, v in entry.items() if k != "activation"}
        s.atomic_json(path, {s._digest(data): legacy})
        before = target.path.read_bytes(), path.read_bytes()
        owner, alive = s.registered_owner(target, data)
        enrollment = a.binding(target, data)
        report = {"old_process_alive": alive, "old_activation_state": str(adapter.states[key]), "check_available": s.check_registration(target, {"fake": adapter}, 1)["available"], "binding_missing": enrollment is None}
        requests = len(adapter.requests)
        spec = WorkerSpec(target, "timers", owner, {"every": 60}, ("git-harness", "timer", "--every", "1m"), enrollment=enrollment)
        with worker(spec, lambda: None, adapters={"fake": adapter}) as (record, duplicate):
            report["worker_published"] = read_workers(target, "timers")[0]["status"]
        report["delivery_status"] = str(deliver(target, "state-loss-test", {"fake": adapter}, 1).status)
        report["adapter_sent"] = adapter.sent
        report["activation_verifications_after_loss"] = len(adapter.requests) - requests
        report["descriptor_and_owner_bytes_unchanged"] = before == (target.path.read_bytes(), path.read_bytes())
        print(json.dumps(report, indent=2))
finally:
    child.terminate()
    child.wait(timeout=5)
