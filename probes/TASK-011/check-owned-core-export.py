"""Offline artifact-path/finally smoke; no native imports or clients."""

import hashlib
import json
import os
import runpy
import tempfile
from pathlib import Path

helper = runpy.run_path(str(Path(__file__).with_name("owned-core-export.py")))
with tempfile.TemporaryDirectory(prefix="task011-export-smoke-") as temporary:
    root = Path(temporary)
    work, native = root / "work", root / "native"
    work.mkdir()
    native.mkdir()
    artifacts = {
        work / "core-a.json": b'{"harness":"fixture"}',
        work / ".core-a.json.runtime/owners.json": b'{"proof":"synthetic"}',
        work / "timers/synthetic.pid": b'{"pid":99999999}',
        work / "history/index.json": b'{"version":1}',
        native / "sessions/date/rollout.jsonl": b'{"synthetic":"native"}\n',
        native / "state_5.sqlite": b"SQLite format 3\x00synthetic",
        native / "config.toml": b'model="fixture-model"\n',
        native / "hooks.json": b'{"hooks":{}}',
    }
    for path, data in artifacts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (native / "auth.json").write_text('{"fixture_auth":"must exclude"}')
    (work / "link").symlink_to(native / "config.toml")
    os.mkfifo(work / "fifo")
    requests = [
        (
            "/v1/responses",
            {
                "model": "fixture-model",
                "input": [
                    {
                        "role": "user",
                        "content": [{"type": "input_text", "text": "TASK011_CORE_IDLE"}],
                    },
                    {"role": "assistant", "content": [{"type": "output_text", "text": "REPLY"}]},
                    {
                        "role": "user",
                        "content": [{"type": "input_text", "text": "TASK011_CORE_BUSY"}],
                    },
                ],
                "instructions": "synthetic",
                "stream": True,
            },
        )
    ]
    try:
        raise AssertionError("deliberate pre-finally failure")
    except AssertionError:
        pass
    finally:
        report = helper["export_roots"]({"core": work, "native": native}, root / "evidence")
        bodies = helper["export_provider_requests"](requests, root / "provider")
    assert report["complete_regular_files"] and not report["atomic_snapshot"]
    for path, data in artifacts.items():
        source_root, label = (work, "core") if path.is_relative_to(work) else (native, "native")
        assert (root / "evidence" / label / path.relative_to(source_root)).read_bytes() == data
    states = {r.get("path"): r["result"] for r in report["files"]}
    assert states["link"] == "link_not_followed" and states["fifo"] == "nonregular_not_read"
    assert states["auth.json"] == "authentication_store_excluded"
    assert not (root / "evidence/native/auth.json").exists()
    assert json.loads((root / "provider/01.json").read_text()) == requests[0][1]
    assert bodies[0]["http_path"] == "/v1/responses"
    limited = helper["export_roots"]({"core": work}, root / "limited", max_file=1)
    assert not limited["complete_regular_files"]
    print(
        json.dumps(
            {
                "result": "passed",
                "regular_files_exact": len(artifacts),
                "finally_after_failure": True,
                "raw_parsed_provider_body_exact": True,
                "symlink_fifo_not_followed": True,
                "authentication_store_excluded": True,
                "limit_recorded_as_incomplete": True,
                "native_invocations": 0,
                "helper_sha256": hashlib.sha256(
                    Path(__file__).with_name("owned-core-export.py").read_bytes()
                ).hexdigest(),
            },
            indent=2,
        )
    )
