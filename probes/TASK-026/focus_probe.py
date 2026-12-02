"""Individual Terms-button focus preparation; no Native execution on import."""

import hashlib
import json
import re
import resource
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import terms_probe as case  # noqa: E402

_original_controls = case.terms_controls
_original_consent = case.consent


def controls(frame):
    info = _original_controls(frame)
    if case.TERMS_HEADER not in frame or "TASK026_NATIVE_CONTEXT_" in frame:
        return info
    rows = frame.splitlines()[:40]
    for y, row in enumerate(rows):
        previous = re.fullmatch(r"\s*([>❯›])\s*Previous\s+\[\s*Done\s*\]\s*", row)
        done = re.fullmatch(
            r"\s*(?:Previous|\[\s*Previous\s*\])\s+([>❯›])\s*(?:Done|\[\s*Done\s*\])\s*", row
        )
        if not previous and not done:
            continue
        item = next((c for c in info["controls"] if c["row"] == y), None)
        if item is None:
            item = {"row": y}
            info["controls"].append(item)
        selected = "Previous" if previous else "Done"
        item.update(
            kind="individual_button",
            label=selected,
            focused=True,
            marker_before=selected,
            marker_column=(previous or done).start(1),
            column=row.index(selected),
            other_label="Done" if previous else "Previous",
        )
    info["controls"].sort(key=lambda c: c["row"])
    focused = [c for c in info["controls"] if c.get("focused")]
    data = [c for c in info["controls"] if c.get("label") == "data_use_optin"]
    hints = {h["hint"] for h in info["key_hints"]}
    if len(data) == 1:
        footer = []
        for y, row in enumerate(rows):
            if re.match(r"^\s*(?:[↑↓←→]|(?:enter|tab|esc|space|pgup|pgdn)\b)", row, re.I):
                footer.append({"row": y, "text": case.redact(row)[:120]})
        info["public_footer_rows"] = footer[:6]
    if (
        len(focused) == len(data) == 1
        and data[0]["checked"]
        and focused[0] != data[0]
        and "enter Confirm" in hints
    ):
        row = rows[focused[0]["row"]]
        if len(row) <= 80:
            focused[0]["public_control_text"] = case.redact(row)
    return info


def consent(frame, actions):
    if case.TERMS_HEADER not in frame:
        return _original_consent(frame, actions)
    if (
        "TASK026_NATIVE_CONTEXT_" in frame
        or "terms" in actions
        or re.search(
            r"approve\s+(?:command|tool)|permission request|sign in with|log in with", frame, re.I
        )
    ):
        return None
    info = controls(frame)
    focused = [c for c in info["controls"] if c.get("focused")]
    data = [c for c in info["controls"] if c.get("label") == "data_use_optin"]
    hints = {h["hint"] for h in info["key_hints"]}
    if len(focused) != 1 or len(data) != 1 or not data[0]["checked"]:
        return None
    moves = actions.count("terms_focus")
    if moves == 0 and focused[0] == data[0] and {"↑/↓ Navigate", "enter Toggle"} <= hints:
        return "terms_focus"
    if (
        moves == 1
        and focused[0].get("marker_before") == "Previous"
        and {"↑/↓ Navigate", "enter Confirm"} <= hints
    ):
        return "terms_focus"
    if (
        moves == 2
        and focused[0].get("marker_before") == "Done"
        and focused[0].get("other_label") == "Previous"
        and "enter Confirm" in hints
    ):
        return "terms"
    return None


def install():
    case.terms_controls = controls
    case.consent = consent


def capsule():
    case.guard()
    assert not case.OUTPUT.exists()
    case.OUTPUT.mkdir(mode=0o700)
    resource.setrlimit(resource.RLIMIT_FSIZE, (2 * 1024 * 1024, 2 * 1024 * 1024))
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import enable_loopback, run_audited_client

    manifest = json.loads(Path(__file__).with_name("focus-manifest.json").read_text())
    for name, expected in manifest["inputs"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == expected, (
            name
        )
    enable_loopback()
    report = {"acceptance": False}
    try:
        result = run_audited_client(
            [sys.executable, "-I", "-B", str(Path(__file__)), "--controller"],
            environment={"HOME": "/tmp", "PATH": "/workspace/works/.venv/bin:/usr/bin:/bin"},
            cwd=Path("/tmp"),
            trace=case.OUTPUT / "network.trace",
            strace="/usr/bin/strace",
            timeout=60,
        )
        report.update(
            exit=result.returncode, stdout_bytes=len(result.stdout), stderr_bytes=len(result.stderr)
        )
    except Exception as error:
        report.update(exit=1, error_type=type(error).__name__)
    case.OUTPUT.joinpath("capsule.json").write_text(json.dumps(report, indent=2))
    return report["exit"]


if __name__ == "__main__":
    if sys.argv[1:] == ["--capsule"]:
        raise SystemExit(capsule())
    if sys.argv[1:] == ["--controller"]:
        install()
        raise SystemExit(case.controller())
    raise SystemExit("explicit private capsule mode required")
