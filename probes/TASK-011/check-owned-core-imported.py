"""Source-only protocol, exact HTTP callback and artifact-path checks. Native/Docker0."""

import ast
import copy
import hashlib
import json
import runpy
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from git_harness.history import HistoryStore
from git_harness.session import Target
from tests.support.offline_provider import Handler, Step, offline_provider

folder = Path(__file__).parent
protocol = runpy.run_path(str(folder / "owned-core-imported-protocol.py"))
recognize = protocol["recognize"]
main = json.loads((folder / "owned-core-diagnostic-native/provider-final/01.json").read_text())
title = json.loads((folder / "owned-core-diagnostic-native/provider-final/02.json").read_text())
root = {"sid": main["client_metadata"]["thread_id"]}
# Exact observed title prefix/DTO, not an inferred substring classifier.
assert title["text"] == protocol["TITLE_FORMAT"]
assert (
    title["input"][-1]["content"][0]["text"] == protocol["TITLE_PREFIX"] + "TASK011_DIAGNOSTIC_IDLE"
)
main["input"][-1]["content"][0]["text"] = protocol["MARKERS"][0]
title["input"][-1]["content"][0]["text"] = protocol["TITLE_PREFIX"] + protocol["MARKERS"][0]
assert recognize(main, root)["kind"] == "main" and recognize(title, root)["kind"] == "title"
assert json.loads(protocol["TITLE_REPLY"]) == {"title": "Verify fixture context"}
negative = []


def refuses(body, expected_root=root):
    try:
        recognize(body, expected_root)
    except ValueError:
        negative.append(True)
    else:
        raise AssertionError("unknown shape accepted")


for field, value in [
    ("model", "unknown"),
    ("stream", False),
    ("input", []),
    ("client_metadata", {}),
]:
    body = copy.deepcopy(main)
    body[field] = value
    refuses(body)
for field, value in [
    ("role", "assistant"),
    ("content", [{"type": "input_image", "image_url": "synthetic"}]),
    ("type", "unknown"),
]:
    body = copy.deepcopy(main)
    body["input"][-1][field] = value
    refuses(body)
body = copy.deepcopy(main)
body["client_metadata"]["x-codex-turn-metadata"] = "{"
refuses(body)
body = copy.deepcopy(main)
body["client_metadata"]["session_id"] = "other"
refuses(body)
body = copy.deepcopy(main)
metadata = json.loads(body["client_metadata"]["x-codex-turn-metadata"])
metadata["thread_source"] = "unknown"
body["client_metadata"]["x-codex-turn-metadata"] = json.dumps(metadata)
refuses(body)
body = copy.deepcopy(main)
body["input"][-1]["content"].append({"type": "input_text", "text": "extra"})
refuses(body)
refuses(main, {"sid": "other"})
refuses(main, {})
body = copy.deepcopy(main)
body["text"] = protocol["TITLE_FORMAT"]
refuses(body)
body = copy.deepcopy(title)
body["text"]["format"]["strict"] = 1
refuses(body)
body = copy.deepcopy(title)
body["text"]["format"]["schema"]["required"] = []
refuses(body)
body = copy.deepcopy(title)
body["input"][-1]["content"][0]["text"] = "unknown title prompt"
refuses(body)
body = copy.deepcopy(title)
body["input"][-1]["content"][0]["text"] = protocol["TITLE_PREFIX"] + "unknown marker"
refuses(body)
body = copy.deepcopy(main)
body["input"].insert(
    -1,
    {
        "type": "message",
        "role": "user",
        "content": [{"type": "input_text", "text": "TASK011_CORE_BUSY"}],
    },
)
assert recognize(body, root)["marker"] == "TASK011_CORE_IDLE"
body["input"][-1]["content"][0]["text"] = "unknown current"
refuses(body)

capsule_name = sys.argv[1] if len(sys.argv) > 1 else "native-owned-core-full.py"
assert capsule_name in {"native-owned-core-full.py", "native-owned-core-observed.py", "native-owned-core-readiness.py", "native-owned-core-zero-turn.py", "native-owned-core-provider.py", "native-owned-core-imported.py"}
parsed = ast.parse((folder / capsule_name).read_text())
callback = next(
    node
    for node in ast.walk(parsed)
    if isinstance(node, ast.FunctionDef) and node.name == "response"
)
original = Handler._responses
with tempfile.TemporaryDirectory(prefix="task011-full-source-smoke-") as temporary:
    out = Path(temporary)
    (out / "selected-root.json").write_text(json.dumps(root))
    (out / "release-busy-provider").touch()  # No actual native turn/hold in this HTTP smoke.
    state = {"main": [], "title": [], "unknown": []}
    scope = {
        "out": out,
        "protocol": protocol,
        "json": json,
        "hashlib": hashlib,
        "replace": replace,
        "state": state,
        "state_lock": threading.Lock(),
        "original_responses": original,
        "time": __import__("time"),
    }
    exec(
        compile(
            ast.Module(body=[callback], type_ignores=[]), "<exact proposed full callback>", "exec"
        ),
        scope,
    )
    Handler._responses = scope["response"]
    try:
        with offline_provider(steps=(Step(),) * 12, max_requests=12) as provider:
            for marker in protocol["MARKERS"]:
                for template, expected in [(main, "main"), (title, "title")]:
                    body = copy.deepcopy(template)
                    body["input"][-1]["content"][0]["text"] = (
                        marker if expected == "main" else protocol["TITLE_PREFIX"] + marker
                    )
                    request = urllib.request.Request(
                        provider.url + "/v1/responses",
                        data=json.dumps(body).encode(),
                        headers={"Content-Type": "application/json"},
                    )
                    with urllib.request.urlopen(request, timeout=2) as response:
                        wire = response.read().decode()
                    events = [
                        json.loads(line[6:])
                        for line in wire.splitlines()
                        if line.startswith("data: ")
                    ]
                    value = next(
                        event["response"]
                        for event in events
                        if event["type"] == "response.completed"
                    )
                    text = value["output"][0]["content"][0]["text"]
                    assert text == (
                        protocol["REPLIES"][marker]
                        if expected == "main"
                        else protocol["TITLE_REPLY"]
                    )
            provider.assert_clean()
            assert (
                len(provider.requests) == 12
                and len(state["main"]) == len(state["title"]) == 6
                and not state["unknown"]
            )
        held = json.loads((out / "busy-provider-entered.json").read_text())
        assert (
            held["marker"] == "TASK011_CORE_BUSY"
            and held["sid"] == root["sid"]
            and held["sequence"] == 3
        )
        # Duplicate main is rejected with complete raw body kept; never a second accepted turn.
        with offline_provider(steps=(Step(),), max_requests=1) as provider:
            request = urllib.request.Request(
                provider.url + "/v1/responses",
                data=json.dumps(main).encode(),
                headers={"Content-Type": "application/json"},
            )
            try:
                urllib.request.urlopen(request, timeout=2)
            except urllib.error.HTTPError as error:
                assert error.code == 422
            else:
                raise AssertionError("duplicate accepted")
            assert (
                len(provider.rejections) == 1
                and len(state["main"]) == 6
                and len(state["unknown"]) == 1
            )
    finally:
        Handler._responses = original
    work = out / "workspace"
    work.mkdir()
    failed = work / "failed-sync"
    failed.mkdir()
    a = HistoryStore(Target(work / "a.json", work))
    c = HistoryStore(Target(work / "c.json", work))
    b = HistoryStore(Target(failed / "b.json", failed))
    assert a.index_path == c.index_path and b.index_path != a.index_path
    with a.writer(create=True):
        pass
    before = a.index_path.read_bytes()
    with b.writer(create=True):
        pass
    b.index_path.write_text("{deliberate isolated failure")
    assert a.index_path.read_bytes() == before and a.snapshot() == c.snapshot()
    print(
        json.dumps(
            {
                "result": "passed",
                "native_invocations": 0,
                "Docker_invocations": 0,
                "exact_observed_title_DTO_prefix": True,
                "negative_shape_checks": len(negative),
                "old_context_BUSY_does_not_select_current_IDLE_hold": True,
                "exact_callback_main": 6,
                "exact_callback_title": 6,
                "proposed_HTTP_ceiling": 12,
                "busy_global_sequence": held["sequence"],
                "busy_semantic_marker": held["marker"],
                "valid_title_JSON": True,
                "duplicate_rejected_with_raw_JSON": True,
                "B_failed_index_isolated_A_C_share": True,
                "capsule_sha256": hashlib.sha256((folder / capsule_name).read_bytes()).hexdigest(),
            },
            indent=2,
        )
    )
