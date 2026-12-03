"""Optional closed checkpoints in existing Mac Codex fixture reports only."""

import json
import os
import stat
import sys
from contextlib import suppress
from pathlib import Path

LIMIT = 16 * 1024
STAGES = {
    "capsule": frozenset(
        {
            "setup",
            "provider_start",
            "configuration",
            "controller_wait",
            "provider_teardown",
            "oracles",
            "final_exports",
            "proxy_teardown",
        }
    ),
    "controller": frozenset(
        {
            "setup",
            "view_new_a",
            "view_new_b",
            "view_resume_a",
            "view_import_c",
            "cli",
            "wait",
            "message",
            "timer_start",
            "normal_close",
            "import_write",
            "history_read",
            "uncertain_send",
            "before_cleanup_export",
            "cleanup",
            "after_cleanup_export",
        }
    ),
}
FILES = {"capsule": "report.json", "controller": "controller.json"}


def checkpoint(output, scope, stage):
    """Reaching a code point proves neither its operation nor a test completed."""
    if sys.platform != "darwin":
        return
    with suppress(Exception):
        if stage in STAGES[scope]:
            (output / FILES[scope]).write_text(
                json.dumps({"incomplete": True, "stage": stage}) + "\n"
            )


def _read(path, root):
    """Bound an optional existing regular JSON file; never wait on FIFO/EOF."""
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        return None
    descriptor = os.open(resolved, os.O_RDONLY | os.O_NONBLOCK)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
            return None
        data = os.read(descriptor, LIMIT + 1)
        if len(data) > LIMIT:
            return None
        return json.loads(data)
    finally:
        os.close(descriptor)


def recover(temporary):
    """Preserve only allowlisted facts before the runner removes its TMPDIR."""
    cases = []
    with suppress(Exception):
        root = Path(temporary).resolve()
        outputs = {
            path.resolve()
            for path in root.glob("native-tests-*/test_owned_core_composition*/codex-evidence")
        }
        if len(outputs) > 11:
            return []
        for output in sorted(outputs):
            if not output.is_relative_to(root):
                continue
            case = {}
            for scope, filename in FILES.items():
                with suppress(Exception):
                    value = _read(output / filename, root)
                    if (
                        type(value) is dict
                        and value.get("incomplete") is True
                        and type(value.get("stage")) is str
                        and value["stage"] in STAGES[scope]
                    ):
                        case[scope] = {"incomplete": True, "stage": value["stage"]}
            with suppress(Exception):
                value = _read(output / "provider-state.json", root)
                if type(value) is dict and all(
                    type(value.get(key)) is list for key in ("main", "title", "unknown")
                ):
                    counts = {key: len(value[key]) for key in ("main", "title", "unknown")}
                    if counts["main"] <= 6 and counts["title"] <= 6 and sum(counts.values()) <= 12:
                        case["recognized_requests"] = counts
            if case:
                cases.append(case)
    return cases
