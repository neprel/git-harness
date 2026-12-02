"""No-image Native bytes/events remain unchanged across the image codec addition."""

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

from git_harness.harnesses.antigravity import history
from git_harness.history import (
    EventKind,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    ToolCallContent,
    ToolResultContent,
    canonical_event_id,
)

root = Path.cwd().parent
name = "git_harness.harnesses.antigravity._image_baseline"
source = subprocess.check_output(
    ["git", "show", "f94b809f:works/src/git_harness/harnesses/antigravity/history.py"], cwd=root
)
module = ModuleType(name)
module.__package__ = "git_harness.harnesses.antigravity"
module.__spec__ = importlib.util.spec_from_loader(name, loader=None)
sys.modules[name] = module
exec(compile(source, "f94b809f/history.py", "exec"), module.__dict__)
values = []
for i, (kind, content, role) in enumerate(
    [
        (EventKind.MESSAGE, MessageContent("seed λ世界"), Role.USER),
        (EventKind.MESSAGE, MessageContent("reply"), Role.ASSISTANT),
        (EventKind.TOOL_CALL, ToolCallContent("A", "read", {"path": "λ"}), Role.ASSISTANT),
        (EventKind.TOOL_RESULT, ToolResultContent("A", "failed", is_error=True), Role.TOOL),
    ]
):
    p = Provenance("fixture", "source", i)
    values.append(PortableEvent(canonical_event_id(p), p, kind, content, role))
args = (
    "11111111-1111-4111-8111-111111111111",
    "22222222-2222-4222-8222-222222222222",
    Path("/generated"),
    "2026-12-01T00:00:00Z",
)
results = []
for length in (2, 4):
    old, old_losses = module.serialize_candidate(values[:length], *args)
    new, losses = history.serialize_candidate(values[:length], *args)
    assert old == new and old_losses == losses
    before, after = module.decode(old, args[0]), history.decode(new, args[0])
    assert before.events == after.events and before.losses == after.losses
    results.append(
        {
            "portable_events": length,
            "native_sha256": hashlib.sha256(new).hexdigest(),
            "bytes_events_losses_exact": True,
        }
    )
print(
    json.dumps(
        {
            "native_executions": 0,
            "baseline": "f94b809f",
            "baseline_source_sha256": hashlib.sha256(source).hexdigest(),
            "current_source_sha256": hashlib.sha256(
                Path(history.__file__).read_bytes()
            ).hexdigest(),
            "old_format": module.FORMAT,
            "new_format": history.FORMAT,
            "cases": results,
        },
        indent=2,
    )
)
