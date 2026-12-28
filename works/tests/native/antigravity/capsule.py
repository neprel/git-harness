"""Pinned Linux ARM/macOS cases against the current installed distribution."""

import hashlib
import json
import os
import platform
import shutil
import stat
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

import git_harness
from tests.support.native_isolation import (
    enable_loopback,
    record_failure,
    run_audited_client,
    verify_isolation,
)
from tests.support.provisioning import verify_client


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


def read_controller_state(path):
    """Read only the same owned regular private snapshot, within its existing bound."""
    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_uid != os.getuid():
            raise ValueError("unsafe private controller report")
        limit = 2 * 1024**2
        if before.st_size > limit:
            raise ValueError("private controller report exceeds existing bound")
        data = stream.read(limit + 1)
        after = os.fstat(stream.fileno())
        if len(data) > limit or (before.st_size, before.st_mtime_ns) != (
            after.st_size,
            after.st_mtime_ns,
        ):
            raise ValueError("private controller report changed while reading")
    return json.loads(data)


def exercise(request, out, *, checkpoint_only=False, delivery_only=False):
    assert not (checkpoint_only and delivery_only)
    assert (sys.platform, platform.machine()) in {
        ("linux", "aarch64"),
        ("darwin", "x86_64"),
        ("darwin", "arm64"),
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
    assert value["schema_version"] == 1
    verify_client(record)
    binary = Path(record["executable"]).resolve(strict=True)
    enable_loopback()
    report["isolation"] = verify_isolation()
    with tempfile.TemporaryDirectory(prefix="gh-agy-native-", dir="/tmp") as temporary:
        progress = request.config.getoption("--native-progress-report", default=None)
        root = Path(temporary) / "native"
        capture_facts = {}
        progress_case = "antigravity-delivery" if delivery_only else "antigravity-checkpoint"

        def checkpoint(stage, pid=None, code=None):
            if not (checkpoint_only or delivery_only):
                return
            from scripts.run_native import closed_antigravity_details, write_incomplete_report

            with suppress(OSError, ValueError, TypeError):
                path = root / "evidence/controller.json"
                state = read_controller_state(path)
                capture_facts.update(closed_antigravity_details(state, progress_case))
            if pid is not None:
                capture_facts["root_pid"] = pid
            if code is not None:
                capture_facts["root_exit"] = code
            write_incomplete_report(
                progress,
                progress_case,
                "capture-" + stage if stage != "evidence-copied" else stage,
                controller=capture_facts,
            )

        returned = False
        try:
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
                    *(
                        ["--progress-report", str(progress)]
                        if (checkpoint_only or delivery_only) and progress
                        else []
                    ),
                ],
                environment={
                    "HOME": temporary,
                    "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
                },
                cwd=Path(temporary),
                **({"progress": checkpoint} if checkpoint_only or delivery_only else {}),
            )
            returned = True
            checkpoint("return")
        finally:
            unwinding = sys.exc_info()[0] is not None
            try:
                if (root / "evidence").exists():
                    shutil.copytree(root / "evidence", out / "observations")
            except Exception:
                if not unwinding:
                    raise
            else:
                if returned and not unwinding:
                    checkpoint("evidence-copied")
        report["controller_exit"] = result.returncode
        report["os_confinement_passed"] = True  # Actual child denials recorded above.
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
