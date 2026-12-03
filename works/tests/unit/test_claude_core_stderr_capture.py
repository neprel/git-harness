"""Actual installed Core main parsing/exits; composer data is qualified and bounded."""

import json
import subprocess
import sys

import pytest

from tests.native.claude import controller
from tests.native.claude import failure_projection as projection
from tests.unit.test_claude_full_failure_content import both, snapshot_state


@pytest.mark.parametrize("tail", [["--help"], ["--unknown-reviewed-counter-argument"]])
def test_actual_Core_main_stdout_stderr_exit_and_arguments_unchanged(tmp_path, tail):
    arguments = [sys.executable, "-I", "-B", "-m", "git_harness", *tail]
    baseline = subprocess.run(arguments, capture_output=True, timeout=5)
    path = tmp_path / "private path 世界-core.stderr"
    changed = controller._core_launch_capture(arguments, path)
    captured = subprocess.run(changed, capture_output=True, timeout=5)
    assert changed[:3] == arguments[:3] and changed[6:] == arguments[5:]
    assert arguments[3:5] == ["-m", "git_harness"]
    assert path.stat().st_mode & 0o777 == 0o600
    assert captured.returncode == baseline.returncode and captured.stdout == baseline.stdout
    assert captured.stderr == b"" and path.read_bytes() == baseline.stderr
    assert (b"usage:" in baseline.stdout) if tail == ["--help"] else (baseline.returncode == 2)


def test_capture_path_never_overwrites_existing_file(tmp_path):
    path = tmp_path / "owned"
    path.write_text("preserve")
    with pytest.raises(FileExistsError):
        controller._core_launch_capture([sys.executable, "-I", "-B", "-m", "git_harness"], path)
    assert path.read_text() == "preserve"


def test_unknown_actual_later_input_rows_preserved_between_nearest_borders_only(
    monkeypatch, tmp_path
):
    state = snapshot_state()
    lines = state["cleanup_observation"]["text"]["stdout"].splitlines()
    lines[36] = ""
    lines[37] = "❯\u00a0[Pasted text #1 +1 lines]"
    state["cleanup_observation"]["text"]["stdout"] = "\n".join(lines) + "\n"
    snapshot = projection.later_message_snapshot(state)
    assert snapshot["composer_region"] == lines[35:39]
    assert snapshot["payload_rows_match"] is False and snapshot["exact_match"] is False
    assert "PRIVATE" not in json.dumps(snapshot)
    saved, stdout = both(monkeypatch, tmp_path, state)
    assert (
        saved["cli_later_snapshot"]["composer_region"]
        == stdout["cli_later_snapshot"]["composer_region"]
        == lines[35:39]
    )


@pytest.mark.parametrize("change", ["no_upper", "no_lower", "too_many", "too_large", "surrogate"])
def test_producer_unavailable_region_is_not_partial_or_surrounding_chat(change):
    state = snapshot_state()
    lines = state["cleanup_observation"]["text"]["stdout"].splitlines()
    if change == "no_upper":
        lines[35] = "no border"
    elif change == "no_lower":
        lines[38] = "no border"
    elif change == "surrogate":
        lines[36] = "\ud800"
    else:
        lines[35] = ""
        upper = 20 if change == "too_many" else 30
        lines[upper] = "─" * 120
        for index in range(upper + 1, 38):
            lines[index] = "界" * 120 if change == "too_large" else "generated input"
    state["cleanup_observation"]["text"]["stdout"] = "\n".join(lines) + "\n"
    assert projection.later_message_snapshot(state)["composer_region"] is None


@pytest.mark.parametrize(
    "region",
    [
        ["not a border", "unknown", "─" * 120],
        ["─" * 120, "unknown", "not a border"],
        ["─" * 120, *([""] * 15), "─" * 120],
        ["─" * 120, *(["界" * 120] * 6), "─" * 120],
    ],
)
def test_public_boundary_rejects_malformed_unbounded_composer_region(region):
    snapshot = projection.later_message_snapshot(snapshot_state())
    snapshot["composer_region"] = region
    assert "cli_later_snapshot" not in projection.closed_text_facts(
        {"cli_later_snapshot": snapshot}
    )
