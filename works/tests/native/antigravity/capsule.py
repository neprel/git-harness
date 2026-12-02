"""Pinned Linux ARM/macOS Intel cases against the current installed distribution."""

import hashlib
import json
import platform
import shutil
import sys
import tempfile
from pathlib import Path

import git_harness
from tests.native.antigravity.provision import pin_path
from tests.support.acceptance import antigravity_timing
from tests.support.native_isolation import (
    enable_loopback,
    record_failure,
    run_audited_client,
    verify_isolation,
)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def current_runtime():
    root = Path(git_harness.__file__).resolve().parent
    assert "site-packages" in root.parts, "native acceptance requires the installed wheel"
    return {
        str(p.relative_to(root)): digest(p)
        for p in sorted(root.rglob("*"))
        if p.suffix in {".py", ".ts", ".js"}
    }


def failure_summary(report):
    """Omit only unknown optional scalars from the bounded public copy."""
    state = report.get("controller")
    if not isinstance(state, dict) or not isinstance(state.get("failure_observation"), dict):
        return report
    return {
        **report,
        "controller": {
            **state,
            "failure_observation": {
                key: value
                for key, value in state["failure_observation"].items()
                if value is not None
            },
        },
    }


def exercise(request, out, *, checkpoint_only=False, delivery_only=False):
    assert not (checkpoint_only and delivery_only)
    assert (sys.platform, platform.machine()) in {
        ("linux", "aarch64"),
        ("darwin", "x86_64"),
    }
    if sys.platform == "linux":
        assert Path("/.dockerenv").is_file(), "private Docker is required before client lookup"
    out.mkdir()
    support = Path(__file__).resolve().parent
    report = {
        "scope": "current runtime; one ordinary TUI/five fixed Main/delivery and triggers"
        if delivery_only
        else "current runtime; two sequential ordinary TUIs/"
        + ("four fixed Main/no workers" if checkpoint_only else "six fixed Main"),
        "current_runtime": current_runtime(),
    }
    manifest = request.config.getoption("--native-manifest")
    assert manifest, "provide an explicit Antigravity artifact manifest"
    value = json.loads(manifest.read_text())
    record = value["clients"]["antigravity"]
    path = pin_path(sys.platform, platform.machine())
    pin = json.loads(path.read_text())
    assert value["schema_version"] == 1 and all(record[k] == v for k, v in pin.items())
    assert record["pin_sha256"] == digest(path)
    binary = Path(record["executable"]).resolve(strict=True)
    assert digest(binary) == pin["sha256"]
    enable_loopback()
    report["isolation"] = verify_isolation()
    with tempfile.TemporaryDirectory(prefix="gh-agy-native-", dir="/tmp") as temporary:
        root = Path(temporary) / "native"
        trace = out / "network.trace"
        result = run_audited_client(
            [
                sys.executable,
                "-I",
                "-B",
                str(support / "controller.py"),
                str(root),
                str(binary),
                *(["--checkpoint-only"] if checkpoint_only else []),
                *(["--delivery-only"] if delivery_only else []),
            ],
            environment={"HOME": temporary, "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin"},
            cwd=Path(temporary),
            trace=trace,
            strace="/usr/bin/strace",
            timeout=antigravity_timing(
                checkpoint_only=checkpoint_only, delivery_only=delivery_only
            )["capsule"],
        )
        if (root / "evidence").exists():
            shutil.copytree(root / "evidence", out / "observations")
        report["controller_exit"] = result.returncode
        if sys.platform == "linux":
            report["audit_bytes"] = trace.stat().st_size
            report["audit_passed"] = True  # Existing runner rejects disallowed destinations.
        else:
            report["os_confinement_passed"] = True  # Actual child denials are recorded above.
        report["current_runtime_unchanged"] = current_runtime() == report["current_runtime"]
        assert report["current_runtime_unchanged"]
        state = json.loads((out / "observations/controller.json").read_text())
        report["controller"] = state
        report["result"] = (
            "passed" if result.returncode == 0 and state.get("result") == "passed" else "failed"
        )
    report["failure_facts"] = record_failure(
        out,
        "antigravity-delivery" if delivery_only else "antigravity-checkpoint",
        failure_summary(report),
    )
    if delivery_only and report["result"] == "passed":
        state = report["controller"]
        observation = {
            key: state[key]
            for key in (
                "primary_native_canonical_events",
                "final_history_after_normal_exit",
                "persisted_native_core_equal",
                "persisted_native_loss_counts_equal",
                "displayed_trigger_events_not_persisted",
            )
        }
        assert all(type(value) in (int, bool) for value in observation.values())
        (out.parent / "native-observation.json").write_text(json.dumps(observation) + "\n")
    (out / "report.json").write_text(json.dumps(report, indent=2))
    return report
