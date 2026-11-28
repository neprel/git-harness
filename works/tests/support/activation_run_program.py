"""Core-owned child with two immediate neutral activation callbacks; no native harness."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import psutil  # noqa: E402

from git_harness import activation, session  # noqa: E402
from git_harness.processes import ProcessIdentity  # noqa: E402
from tests.support.activation_harness import ActivationHarness  # noqa: E402


def main():
    target = session.Target(Path(sys.argv[1]), Path.cwd())
    adapter = ActivationHarness()
    process = psutil.Process()
    identity = ProcessIdentity(process.pid, process.create_time())
    previous = None
    labels = []
    for sid in ("A", "B"):
        if previous is not None:
            adapter.retire(previous.key)
        key = activation.ActivationKey(
            str(target.path),
            str(target.launch_directory),
            adapter.name,
            sid,
            session.local_boot(),
            activation.namespace(),
            identity,
            "view-" + sid,
        )
        responder = activation.ResponderIdentity(identity, key.boot, key.namespace, "fixture")
        invocation = activation.ActivationInvocation(key, responder, "invocation-" + sid)
        adapter.add(invocation)
        native = session.NativeSession(
            adapter.name,
            sid,
            Path.cwd(),
            owner=session.RuntimeOwner("", identity, "placeholder"),
            invocation=invocation,
        )
        data = session.register(target, native, adapter, 2, adapters={adapter.name: adapter})
        labels.append(data["agent_id"])
        previous = invocation
    assert labels[0] != labels[1]
    return 17


if __name__ == "__main__":
    raise SystemExit(main())
