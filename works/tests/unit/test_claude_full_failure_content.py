"""Whole generated dialog only; later existing cleanup comparison is no admission proof."""

import json
from unittest.mock import Mock

import pytest

from tests.native.claude import controller
from tests.native.claude import failure_projection as projection
from tests.support.native_isolation import record_failure
from tests.unit.test_claude_failure_stdout import emit, fact


def both(monkeypatch, tmp_path, state):
    saved = record_failure(tmp_path / "case", "claude-ordinary", {"controller": state})
    row = fact()
    row["observation"].update(saved["observation"])
    stdout = json.loads(emit(monkeypatch, [row]))["native_failure_facts"][0]["observation"]
    assert "PRIVATE" not in json.dumps(saved) and "PRIVATE" not in json.dumps(stdout)
    return saved["observation"], stdout


def test_entire_generated_region_unknown_labels_selectors_blank_lines_spacing_both_outputs(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(projection.sys, "platform", "darwin")
    region = [
        "  " + projection._MCP_HEADER,
        "",
        "    MCP servers may execute code or access system resources.",
        "    Use this MCP server",
        "    Use this and all future MCP servers in this project",
        "  ⦿\u2009Unknown generated choice with different spacing",
        "",
        "  " + projection._MCP_FOOTER,
    ]
    raw = ["PRIVATE chat/config before", *region, "PRIVATE chat/config after"]
    assert projection._consent_region(raw) == region
    actions, state = [], {}
    with pytest.raises(RuntimeError):
        controller.decline_managed_mcp("\n".join(raw), state, lambda *args: actions.append(args))
    assert not actions
    saved, stdout = both(monkeypatch, tmp_path, state)
    assert saved["mcp_consent_region"] == stdout["mcp_consent_region"] == region


@pytest.mark.parametrize(
    "kind",
    [
        "missing_footer",
        "duplicate_header",
        "duplicate_footer",
        "reversed",
        "17lines",
        "2049bytes",
        "longline",
        "surrogate",
        "nul",
    ],
)
def test_no_partial_truncation_or_outside_region_acceptance(kind):
    region = [projection._MCP_HEADER, "Unknown generated option", projection._MCP_FOOTER]
    if kind == "missing_footer":
        region.pop()
    elif kind == "duplicate_header":
        region.insert(1, projection._MCP_HEADER)
    elif kind == "duplicate_footer":
        region.append(projection._MCP_FOOTER)
    elif kind == "reversed":
        region.reverse()
    elif kind == "17lines":
        region[1:2] = [""] * 15
    elif kind == "2049bytes":
        region[1:2] = ["界" * 120] * 6
    elif kind == "longline":
        region[1] = "x" * 121
    elif kind == "surrogate":
        region[1] = "\ud800"
    else:
        region[1] = "\0"
    assert projection._consent_region(region) == []
    assert "mcp_consent_region" not in projection.closed_text_facts({"mcp_consent_region": region})


def snapshot_state():
    payload = controller.PAYLOAD
    parts = payload.split("\n")
    lines = [""] * 40
    lines[0] = "PRIVATE conversation/config above composer"
    lines[35], lines[38] = "─" * 120, "─" * 120
    lines[36], lines[37] = "❯\u00a0" + parts[0], "  " + parts[1]
    lines[39] = "  Press Ctrl-C again to exit"
    return {
        "cli": [{"argv": ["message", payload], "exit": 5}],
        "cleanup_observation": {
            "text": {"exit": 0, "stdout": "\n".join(lines) + "\n"},
            "fields": {"exit": 0, "stdout": "123\t0\t\t120\t40\t19\t37\n"},
        },
    }


@pytest.mark.parametrize(
    "change", ["none", "cursor", "footer", "payload", "lower_border", "old_fields"]
)
def test_existing_later_snapshot_compares_known_payload_not_chat_and_never_uses_cached_cursor(
    monkeypatch, tmp_path, change
):
    state = snapshot_state()
    if change == "cursor":
        state["cleanup_observation"]["fields"]["stdout"] = "123\t0\t\t120\t40\t18\t37\n"
    if change == "old_fields":
        state["cleanup_observation"]["fields"]["stdout"] = "123\t0\t\n"
        state["failure_observation"] = {"screen_cursor_x": 19, "screen_cursor_y": 37}
    text = state["cleanup_observation"]["text"]["stdout"]
    if change == "footer":
        text = text.replace("  Press Ctrl-C again to exit", "  Unknown generated footer")
    if change == "payload":
        text = text.replace("exact second line", "different second line")
    if change == "lower_border":
        lines = text.splitlines()
        lines[38] = "?" * 120
        text = "\n".join(lines) + "\n"
    state["cleanup_observation"]["text"]["stdout"] = text
    snapshot = projection.later_message_snapshot(state)
    assert snapshot["later_than_cli"] is True
    assert snapshot["exact_match"] == (None if change == "old_fields" else change == "none")
    assert snapshot["payload_rows_match"] == (
        None if change == "old_fields" else change != "payload"
    )
    if change == "old_fields":
        assert snapshot["cursor_x"] is None
    if change == "footer":
        assert (
            snapshot["footer"] == "  Unknown generated footer" and snapshot["footer_known"] is False
        )
    if change == "lower_border":
        assert snapshot["footer"] is None
    saved, stdout = both(monkeypatch, tmp_path, state)
    assert saved["cli_later_snapshot"] == stdout["cli_later_snapshot"] == snapshot


@pytest.mark.parametrize(
    "change", ["extra", "bool", "cursor", "footer_no_border", "footer_long", "not_later"]
)
def test_snapshot_output_boundaries_reject_unclosed_objects(change):
    snapshot = projection.later_message_snapshot(snapshot_state())
    if change == "extra":
        snapshot["path"] = "PRIVATE"
    elif change == "bool":
        snapshot["width"] = True
    elif change == "cursor":
        snapshot["cursor_x"] = 120
    elif change == "footer_no_border":
        snapshot["lower_border_match"] = False
    elif change == "footer_long":
        snapshot["footer"] = "x" * 121
    else:
        snapshot["later_than_cli"] = False
    assert "cli_later_snapshot" not in projection.closed_text_facts(
        {"cli_later_snapshot": snapshot}
    )


def test_optional_later_comparison_failure_preserves_existing_CLI_reason(monkeypatch, tmp_path):
    monkeypatch.setattr(
        projection, "later_message_snapshot", Mock(side_effect=RuntimeError("PRIVATE"))
    )
    state = snapshot_state()
    state["failure_observation"] = {"cli_reason": "text pasted; submission unverified"}
    saved, stdout = both(monkeypatch, tmp_path, state)
    assert saved["cli_reason"] == stdout["cli_reason"] == "text pasted; submission unverified"
    assert "cli_later_snapshot" not in saved
