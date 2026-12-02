"""Semantic Gemini seed normalization; no Native on import."""

import hashlib
import json
import re
import resource
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import right_probe as prior  # noqa: E402

TRACE_LIMIT = 16 * 1024 * 1024
CONTROLLER_LIMIT = 2 * 1024 * 1024
_original_submit_step = prior.submit_step


def composer(frame, cursor, output, expected=""):
    if not prior.case.composer_candidate(frame) or not prior.case.paste_active(output):
        return False
    rows = frame.splitlines()
    x, y = cursor
    if not 0 <= y < len(rows):
        return False
    literal = "> " + expected
    if rows[y].rstrip() != literal.rstrip() or not 0 <= x < 120:
        return False
    if x not in ((0, len(literal)) if expected else (2,)):
        return False
    if sum(bool(re.match(r"^>(?: |$)", row)) for row in rows) != 1:
        return False
    return not (not expected and "TASK026_NATIVE_CONTEXT_" in frame)


def submit_step(view, frame, cursor, provider, state, write):
    # This is our own fresh first-use experiment, not product terminal attestation.
    # Physical x is diagnostic after paste; exact current text/row and origin bind it.
    if state.get("pasted"):
        observations = state.get("observations", [])
        if (
            len(observations) != 1
            or observations[0].get("readback") is not False
            or observations[0].get("cursor") != [2, cursor[1]]
        ):
            return None
        from ready_fixture import SEED

        if composer(frame, cursor, view.output, SEED):
            state["strict_readback_oracle"] = cursor[0] == 2 + len(SEED)
            state["submission_scope"] = "controlled_first_use_experiment"
    return _original_submit_step(view, frame, cursor, provider, state, write)


def install():
    import semantic_fixture

    sys.modules["ready_fixture"] = semantic_fixture
    prior.install()
    prior.case.composer = composer
    prior.submit_step = submit_step


def complete_trace(raw, tracer_exit, controller_report):
    """Prefix parsing cannot replace normal completion and a finite intact trace."""
    return (
        tracer_exit in (0, 1)
        and controller_report
        and 0 < len(raw) < TRACE_LIMIT
        and raw.endswith(b"\n")
    )


def native_turns(report):
    """A fixed HTTP response alone does not prove a Native assistant turn."""
    from semantic_fixture import REPLY, SEED

    if not isinstance(report, dict) or len(report.get("verified_ids", [])) != 1:
        return False
    turns = [
        item
        for step in report.get("history", {}).get("steps", [])
        for item in step.get("synthetic", [])
    ]
    return {"role": "user", "text": SEED} in turns and {"role": "assistant", "text": REPLY} in turns


def capsule():
    prior.case.guard()
    output = prior.case.OUTPUT
    assert not output.exists()
    output.mkdir(mode=0o700)
    # The tracer is owned by this parent. The unchanged controller lowers its
    # own and Native children's limits back to2MiB before any TUI work.
    resource.setrlimit(resource.RLIMIT_FSIZE, (TRACE_LIMIT, TRACE_LIMIT))
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("semantic-manifest.json").read_text())
    for name, expected in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == expected, (
            name
        )
    enable_loopback()
    report = {
        "acceptance": False,
        "trace_limit_bytes": TRACE_LIMIT,
        "controller_file_limit_bytes": CONTROLLER_LIMIT,
        "audit_status": "failed_or_unknown",
    }
    trace = output / "network.trace"
    try:
        result = run_audited_client(
            [sys.executable, "-I", "-B", str(Path(__file__)), "--controller"],
            environment={"HOME": "/tmp", "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin"},
            cwd=Path("/tmp"),
            trace=trace,
            strace="/usr/bin/strace",
            timeout=60,
        )
        raw = trace.read_bytes()
        try:
            controller_data = json.loads((output / "terms.json").read_text())
            controller_report = isinstance(controller_data, dict)
        except (OSError, ValueError):
            controller_report = False
            controller_data = None
        turns_verified = native_turns(controller_data)
        complete = complete_trace(raw, result.returncode, controller_report)
        report.update(
            controller_exit=result.returncode,
            trace_bytes=len(raw),
            trace_complete=complete,
            audit_status="passed" if complete else "incomplete",
            native_turns_verified=turns_verified,
            exit=result.returncode
            if complete and (result.returncode != 0 or turns_verified)
            else 1,
            stdout_bytes=len(result.stdout),
            stderr_bytes=len(result.stderr),
        )
    except Exception as error:
        report.update(exit=1, error_type=type(error).__name__)
    if trace.exists():
        report["trace_bytes"] = trace.stat().st_size
    output.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    if sys.argv[1:] == ["--capsule"]:
        raise SystemExit(capsule())
    if sys.argv[1:] == ["--controller"]:
        install()
        raise SystemExit(prior.controller())
    raise SystemExit("explicit private capsule mode required")
