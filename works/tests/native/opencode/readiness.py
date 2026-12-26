"""Wait for the initial OpenCode state without changing its enrolled identity."""

import json
import time
from contextlib import suppress


def registration_bytes(target):
    """Observe descriptor bytes and any retired file without requiring its creation."""
    paths = target.path, target.runtime_directory / "owners.json"
    return tuple(path.read_bytes() if path.exists() else None for path in paths)


def wait_initial(target, data, sid, original, check, *, idle=False, observe=None):
    assert json.loads(original[0]) == data
    assert data["harness"] == "opencode" and data["opencode"]["session_id"] == sid
    while True:
        assert registration_bytes(target) == original
        result = check()
        if observe is not None:
            with suppress(Exception):
                observe(result)
        assert registration_bytes(target) == original
        payload = json.loads(result.stdout)
        assert isinstance(payload, dict)
        assert payload["target"] == str(target.path)
        assert payload["agent_id"] == data["agent_id"] and payload["harness"] == "opencode"
        assert payload["session_id"] == sid
        assert payload["available"] is None or type(payload["available"]) is bool
        state = result.returncode, payload["available"], payload["status"]
        assert state in {
            (5, None, "unknown"),
            (3, False, "offline"),
            (0, True, "busy"),
            (0, True, "idle"),
        }
        if state == (0, True, "idle") or not idle and state == (0, True, "busy"):
            return result
        time.sleep(0.05)
