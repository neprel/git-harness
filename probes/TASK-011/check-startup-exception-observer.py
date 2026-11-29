"""Synthetic Python exception/DTO capture only. Docker/native/product imports0."""

import json
import runpy
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

observer = runpy.run_path(str(Path(__file__).with_name("startup-exception-observer.py")))
with tempfile.TemporaryDirectory(prefix="task011-exception-observer-") as temporary:
    root = Path(temporary)
    origin = root / "launch.py"
    out = root / "evidence"
    native_row = SimpleNamespace(
        session_id="synthetic-root",
        cwd=root,
        path=None,
        status="notLoaded",
        active_flags=(),
        direct_input=False,
        loaded=True,
        parent_id=None,
        ephemeral=False,
    )
    owned = {}
    exec(
        compile(
            'def root():\n    row=native_row\n    secret="MUST_NOT_CAPTURE"\n    raise ValueError("synthetic root not ready")\n',
            str(root / "owned.py"),
            "exec",
        ),
        {"native_row": native_row},
        owned,
    )
    namespace = {"run": owned["root"]}
    exec(
        compile(
            "def main():\n    try:\n        run()\n    except ValueError:\n        return 5\n",
            str(origin),
            "exec",
        ),
        namespace,
    )
    before = sys.gettrace()
    try:
        observer["install"](out, origin)
        assert namespace["main"]() == 5
        # Same name/different module and successful main must not add observations.
        other = {}
        exec(
            compile(
                'def main():\n    try:\n        raise ValueError("irrelevant")\n    except ValueError:\n        return 7\n',
                str(root / "other.py"),
                "exec",
            ),
            other,
        )
        assert other["main"]() == 7
        ok = {}
        exec(compile("def main():\n    return 0\n", str(origin), "exec"), ok)
        assert ok["main"]() == 0
    finally:
        sys.settrace(before)
    raw = (out / "exceptions.jsonl").read_text()
    values = [json.loads(line) for line in raw.splitlines()]
    assert len(values) == 1 and values[0]["message"] == "synthetic root not ready"
    assert values[0]["stages"][-1]["function"] == "root"
    fields = values[0]["stages"][-1]["root_fields"]
    assert (
        fields["status"] == "notLoaded"
        and fields["loaded"] is True
        and fields["direct_input"] is False
    )
    assert "MUST_NOT_CAPTURE" not in raw and "secret" not in raw
    # The API dictionary whitelist must exclude unrelated/auth-like fields.
    api_scope = {}
    api_globals = {
        "native_row": {
            "id": "synthetic-root",
            "sessionId": "synthetic-root",
            "status": {"type": "notLoaded"},
            "cwd": str(root),
            "secret": "MUST_NOT_CAPTURE",
        }
    }
    exec(
        compile(
            'def thread():\n    row=native_row\n    raise ValueError("synthetic metadata invalid")\n',
            str(root / "api.py"),
            "exec",
        ),
        api_globals,
        api_scope,
    )
    namespace["run"] = api_scope["thread"]
    try:
        observer["install"](out, origin)
        assert namespace["main"]() == 5
    finally:
        sys.settrace(before)
    values = [json.loads(line) for line in (out / "exceptions.jsonl").read_text().splitlines()]
    assert len(values) == 2 and values[-1]["stages"][-1]["function"] == "thread"
    assert "secret" not in values[-1]["stages"][-1]["root_fields"]
    assert "MUST_NOT_CAPTURE" not in (out / "exceptions.jsonl").read_text()
    # Broken export must still leave original caught exception and return5 unchanged.
    bad = root / "not-directory"
    bad.write_text("fixture")
    try:
        observer["install"](bad, origin)
        assert namespace["main"]() == 5
    finally:
        sys.settrace(before)
    print(
        json.dumps(
            {
                "result": "passed",
                "native_invocations": 0,
                "Docker_invocations": 0,
                "original_exception_caught_and_exit5_unchanged": True,
                "actual_failing_source_stage_captured": True,
                "bounded_root_DTO_only": True,
                "unrelated_locals_not_recorded": True,
                "success_and_other_module_ignored": True,
                "export_failure_does_not_replace_product_result": True,
            },
            indent=2,
        )
    )
