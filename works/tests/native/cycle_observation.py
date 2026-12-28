"""Closed optional same-capture cycle facts; never Native/input authority."""

import hashlib
import re


def empty_input_facts(frame, cursor):
    rows = frame.splitlines()
    values = {
        "at_empty_predicate": True,
        "frame_sha256": hashlib.sha256(frame.encode()).hexdigest(),
        "frame_nonempty": bool(frame),
        "row_count": len(rows),
        "cursor_x": None,
        "cursor_y": None,
    }
    flags = dict.fromkeys(
        (
            "rows_40",
            "cursor_inside",
            "cursor_x_two",
            "prompt_empty",
            "prompt_prefix",
            "upper_border",
            "lower_border",
        )
    )
    if frame:
        x, y = cursor
        row = rows[y] if 0 <= y < len(rows) else None
        flags.update(
            rows_40=len(rows) == 40,
            cursor_inside=0 < y < 39,
            cursor_x_two=x == 2,
            prompt_empty=row is not None and row.rstrip() == "❯",
            prompt_prefix=row is not None and row.startswith("❯\u00a0"),
            upper_border=0 < y < len(rows) and rows[y - 1] == "─" * 120,
            lower_border=0 <= y < len(rows) - 1 and rows[y + 1] == "─" * 120,
        )
        values.update(cursor_x=x, cursor_y=y)
    return {**values, **flags, "exact_match": bool(frame) and all(flags.values())}


def closed_cycle_details(state):
    """Same closed shape for artifact collection; cached fields need not be atomic."""

    def text(value, maximum):
        try:
            return (
                type(value) is str
                and len(value) <= maximum
                and len(value.encode()) <= maximum * 4
                and all(ord(c) >= 32 or c == "\t" for c in value)
            )
        except UnicodeError:
            return False

    def integer(value, low, high):
        return type(value) is int and low <= value <= high

    def digest(value):
        return type(value) is str and re.fullmatch(r"[a-f0-9]{64}", value) is not None

    harnesses = {"codex", "claude", "opencode", "pi", "antigravity"}
    values = {
        "cached_state": True,
        "last_frame": None,
        "claude_empty_input": None,
        "last_current_error": None,
        "last_current_code": None,
        "last_probe": None,
        "completion_observation": None,
    }
    frame = state.get("last_frame")
    if type(frame) is dict and frame.get("harness") in harnesses and digest(frame.get("sha256")):
        rows = frame.get("rows")
        valid_rows = (
            type(rows) is list and len(rows) <= 40 and all(text(line, 120) for line in rows)
        )
        status = "available" if valid_rows else "invalid" if rows is not None else "unavailable"
        if rows is None and frame.get("rows_status") in {"unavailable", "invalid", "oversize"}:
            status = frame["rows_status"]
        actions, labels = frame.get("consent_actions"), frame.get("known_labels")
        values["last_frame"] = {
            "harness": frame["harness"],
            "sha256": frame["sha256"],
            "rows": rows if valid_rows else None,
            "rows_status": status,
            "consent_actions": actions
            if type(actions) is list
            and len(actions) <= 32
            and all(text(line, 80) for line in actions)
            else None,
            "known_labels": labels
            if type(labels) is list and len(labels) <= 32 and all(text(line, 80) for line in labels)
            else None,
        }
    empty = state.get("claude_empty_input")
    flags = {
        "rows_40",
        "cursor_inside",
        "cursor_x_two",
        "prompt_empty",
        "prompt_prefix",
        "upper_border",
        "lower_border",
    }
    if (
        type(empty) is dict
        and set(empty)
        == flags
        | {
            "at_empty_predicate",
            "frame_sha256",
            "frame_nonempty",
            "row_count",
            "cursor_x",
            "cursor_y",
            "exact_match",
        }
        and empty["at_empty_predicate"] is True
        and digest(empty["frame_sha256"])
        and type(empty["frame_nonempty"]) is bool
        and type(empty["exact_match"]) is bool
        and integer(empty["row_count"], 0, 20000)
        and (
            empty["frame_nonempty"] is False
            and empty["row_count"] == 0
            and empty["cursor_x"] is None
            and empty["cursor_y"] is None
            and all(empty[key] is None for key in flags)
            and empty["exact_match"] is False
            or empty["frame_nonempty"] is True
            and all(integer(empty[key], 0, 9999) for key in ("cursor_x", "cursor_y"))
            and all(type(empty[key]) is bool for key in flags)
            and empty["exact_match"] == all(empty[key] for key in flags)
        )
    ):
        values["claude_empty_input"] = empty
    for key, pattern in (
        ("last_current_error", r"[A-Za-z_][A-Za-z_0-9]{0,63}"),
        ("last_current_code", r"[a-z_]{1,64}"),
    ):
        value = state.get(key)
        if type(value) is str and re.fullmatch(pattern, value):
            values[key] = value
    probe = state.get("last_probe")
    if (
        type(probe) is dict
        and set(probe) == {"harness", "available", "activity"}
        and probe["harness"] in harnesses
        and (probe["available"] is None or type(probe["available"]) is bool)
        and probe["activity"] in {"idle", "busy", "waiting", "offline", "unknown"}
    ):
        values["last_probe"] = probe
    completed = state.get("completion_observation")
    if (
        type(completed) is dict
        and set(completed) == {"tool_result", "reply_visible", "receiving_idle"}
        and type(completed["tool_result"]) is bool
        and all(value is None or type(value) is bool for value in completed.values())
        and (
            completed["tool_result"]
            or completed["reply_visible"] is completed["receiving_idle"] is None
        )
        and (completed["reply_visible"] is True or completed["receiving_idle"] is None)
    ):
        values["completion_observation"] = completed
    closing = state.get("closing_foreground")
    if (
        type(closing) is dict
        and closing.get("harness") in harnesses
        and integer(closing.get("pid"), 1, 2**31 - 1)
        and type(closing.get("created_at")) in (int, float)
        and 0 < closing["created_at"] < 1e12
        and closing.get("expected_exit") == 0
        and type(closing.get("expected_exit")) is int
        and "exit" in closing
        and (closing["exit"] is None or integer(closing["exit"], -255, 255))
    ):
        record = {
            key: closing[key] for key in ("harness", "pid", "created_at", "expected_exit", "exit")
        }
        if type(closing.get("forced_cleanup")) is bool:
            record["forced_cleanup"] = closing["forced_cleanup"]
        if "service_stop_exit" in closing and (
            closing["service_stop_exit"] is None or integer(closing["service_stop_exit"], -255, 255)
        ):
            record["service_stop_exit"] = closing["service_stop_exit"]
        values["closing_foreground"] = record
    if "premature_foreground_exit" in state and (
        state["premature_foreground_exit"] is None
        or integer(state["premature_foreground_exit"], -255, 255)
    ):
        values["premature_foreground_exit"] = state["premature_foreground_exit"]
    return (
        values
        if any(value is not None for key, value in values.items() if key != "cached_state")
        else {}
    )
