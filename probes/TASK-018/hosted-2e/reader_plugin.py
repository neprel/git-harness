"""Experimental pytest bootstrap; no adapter or Native fact patches."""
import json
from pathlib import Path

from reader_observer import counts


def pytest_configure(config):
    from tests.support import native_isolation
    original = native_isolation.run_audited_client

    def audited(argv, **kwargs):
        assert Path(argv[-2]).as_posix() == "/workspace/works/tests/native/claude/controller.py"
        output = Path(argv[-1])
        argv = [*argv[:-2], "/opt/reader/reader_observer.py", argv[-1]]
        assert kwargs["strace"] == "/usr/bin/strace" and kwargs["timeout"] == 103
        kwargs["strace"] = "/opt/reader/reader-strace"
        try:
            return original(argv, **kwargs)
        finally:
            value = json.loads((output / "reader-order.json").read_text())
            trace = kwargs["trace"]
            assert trace.stat().st_size < 16 * 1024 * 1024
            dispatch = value["dispatches"]
            assert len(dispatch) == 1
            value["tty_io"] = counts(trace.read_text(), value["snapshots"], dispatch[0]["before_ns"], value["failure_ns"])
            value["raw_buffers_exported"] = False
            Path("/tmp/reader-order.json").write_text(json.dumps(value, indent=2) + "\n")

    native_isolation.run_audited_client = audited
