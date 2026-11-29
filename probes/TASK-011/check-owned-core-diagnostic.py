"""Exact capsule callback HTTP/export/bootstrap smoke; zero native clients."""

import ast
import hashlib
import json
import runpy
import sys
import tempfile
import urllib.request
from dataclasses import replace
from pathlib import Path

from git_harness.history import HistoryStore
from git_harness.session import Target

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))

from tests.support.offline_provider import Handler, Step, offline_provider

folder = Path(__file__).parent
capsule = folder / "native-owned-core-diagnostic.py"
source = capsule.read_text()
parsed = ast.parse(source)
callback = next(
    node
    for node in ast.walk(parsed)
    if isinstance(node, ast.FunctionDef) and node.name == "response"
)
original = Handler._responses
helper = runpy.run_path(str(folder / "owned-core-export.py"))
with tempfile.TemporaryDirectory(prefix="task011-diagnostic-smoke-") as temporary:
    out = Path(temporary)
    space = {
        "out": out,
        "json": json,
        "hashlib": hashlib,
        "replace": replace,
        "original_responses": original,
    }
    exec(
        compile(ast.Module(body=[callback], type_ignores=[]), "<exact frozen response>", "exec"),
        space,
    )
    Handler._responses = space["response"]
    requests = [
        {
            "model": "fixture-model",
            "input": [
                {
                    "role": "user",
                    "content": [{"type": "input_text", "text": "TASK011_DIAGNOSTIC_IDLE"}],
                }
            ],
        },
        {
            "model": "fixture-model",
            "input": [
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": "Generate title for TASK011_DIAGNOSTIC_IDLE"}
                    ],
                }
            ],
            "instructions": "synthetic auxiliary request",
        },
        {
            "model": "fixture-model",
            "input": [
                {"role": "user", "content": [{"type": "input_text", "text": "older"}]},
                {"role": "assistant", "content": [{"type": "output_text", "text": "reply"}]},
                {"role": "user", "content": [{"type": "input_text", "text": "current"}]},
            ],
        },
    ]
    try:
        with offline_provider(steps=(Step(),) * 3, max_requests=3) as provider:
            for body in requests:
                request = urllib.request.Request(
                    provider.url + "/v1/responses",
                    data=json.dumps(body).encode(),
                    headers={"Content-Type": "application/json"},
                )
                with urllib.request.urlopen(request, timeout=2) as response:
                    value = json.load(response)
                assert value["output"][0]["content"][0]["text"] == "TASK011_DIAGNOSTIC_REPLY"
            provider.assert_clean()
            assert len(provider.requests) == 3
        manifests = helper["export_provider_requests"](provider.requests, out / "provider-final")
    finally:
        Handler._responses = original
    observations = [
        json.loads(line) for line in (out / "provider-observations.jsonl").read_text().splitlines()
    ]
    assert observations[2]["last_user"] == requests[2]["input"][-1]
    for sequence, body in enumerate(requests, 1):
        assert json.loads((out / f"provider-live/{sequence:02d}.json").read_text()) == body
        assert json.loads((out / f"provider-final/{sequence:02d}.json").read_text()) == body
    work = out / "work"
    work.mkdir()
    other = out / "other"
    other.mkdir()
    a = HistoryStore(Target(work / "a.json", work))
    c = HistoryStore(Target(work / "c.json", work))
    b = HistoryStore(Target(other / "b.json", other))
    assert a.index_path == c.index_path and a.index_path != b.index_path
    with a.writer(create=True):
        pass
    assert c.snapshot() == a.snapshot() and b.snapshot() is None
    report = {
        "result": "passed",
        "native_invocations": 0,
        "exact_frozen_callback_http_requests": 3,
        "full_live_and_final_provider_JSON_exact": True,
        "latest_user_observation_structural": True,
        "A_C_intentionally_shared_history": str(a.index_path.relative_to(out)),
        "B_isolated_history": str(b.index_path.relative_to(out)),
        "capsule_compiles": True,
        "controller_compiles": True,
        "exporter_compiles": True,
        "capsule_sha256": hashlib.sha256(capsule.read_bytes()).hexdigest(),
    }
    for name in ["owned-core-diagnostic-controller.py", "owned-core-export.py"]:
        compile((folder / name).read_text(), name, "exec")
    print(json.dumps(report, indent=2))
