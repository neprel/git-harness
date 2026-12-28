"""Optional failed-case facts only; never Native identity or input authority."""

import json
import math
import os
import re
import stat
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

from git_harness.harnesses.claude import metadata
from git_harness.harnesses.claude.history import _json

IMPORTED_STATE_LIMIT = 2 * 1024**2
IMPORTED_STAGES = frozenset(
    {
        "entry",
        "native preparation",
        "project configuration",
        "import seed",
        "candidate probe",
        "import admission",
        "import reuse",
        "launch",
        "receiving probe",
        "inbox delivery",
        "reply wait",
        "idle",
        "history sync",
        "native exit",
        "history check",
        "reuse check",
        "complete",
    }
)


_CLI_REASONS = {
    "registered runtime is obsolete",
    "runtime ownership is unverified",
    "registered runtime changed",
    "selected harness is unsupported",
    "expected activation binding is missing or changed",
    "session availability is unknown",
    "session is offline",
    "session cannot safely accept input",
    "native admission is uncertain",
    "Claude native channel is unavailable; safe tmux only",
    "Claude channel made no native write",
    "Claude channel write is not native admission",
    "text contains terminal controls",
    "safe foreground pane is unverified",
    "pane or input state changed",
    "text pasted; submission unverified",
    "terminal input submitted; processing unverified",
    "text may be pasted; ownership verification failed",
    "tmux operation failed",
    "invalid activation time budget",
    "activation operation exceeded its total time budget",
    "target mutation lock is busy",
    "Claude history has invalid native identity",
    "Claude history origin path is invalid",
    "Claude history origin path is not canonical",
    "Claude home cannot be identified",
    "Claude home must contain an absolute path",
    "relative Claude home is not supported",
    "worker did not initialize within timeout",
    "worker exited before initialization",
    "published worker could not be verified",
    "equivalent worker is initializing",
    "timer runtime ownership is unverified",
    "worker bootstrap no longer matches its runtime",
    "worker runtime ownership is unverified",
    "worker lacks exact captured enrollment",
    "ownership changed during worker initialization",
    "worker enrollment changed during initialization",
    "trigger registration was removed or its owner changed",
    "trigger registration became unverified",
    "trigger owner is unverified",
    "required activation binding is missing",
    "exact activation is not verified current",
    "operating system operation failed",
    "trigger session remained confirmed unavailable",
    "trigger harness is unsupported",
    "trigger availability probe is unsupported",
}
_CLI_STATUSES = {"accepted", "unavailable", "unsupported", "deferred", "uncertain"}
_CLI_TRANSPORTS = {"native", "tmux", "none"}
_CLI_ERROR_CODES = {
    "uncertain_owner",
    "history_conflict",
    "invalid_environment",
    "invalid_registration",
    "lock_timeout",
    "uncertain_snapshot",
    "worker_start_failed",
    "worker_start_timeout",
    "worker_busy",
    "owner_changed",
    "invalid_worker",
    "session_unavailable",
    "unsupported",
    "operation_failed",
}
_TIMER_LOG_STATUSES = {
    "missing",
    "empty",
    "unknown",
    "invalid",
    "oversize",
    "unavailable",
    "error-found",
}
_MCP_HEADER = "New MCP server found in this project: git-harness"
_MCP_FOOTER = "Enter to confirm · Esc to cancel"
_MCP_OPTIONS = (
    "Use this MCP server",
    "Use this and all future MCP servers in this project",
    "Continue without using this MCP server",
)
_CHANNEL_PREFIX = "git-harness: Claude channel failure "
_CHANNEL_SCHEMA = {
    "phase": 6,
    "type": 8,
    "site": 10,
    "last_callback": 2,
    "last_type": 8,
    "last_file": 12,
    "last_line": 1_000_000,
    "code": 4,
    "file": 12,
    "line": 1_000_000,
}
_CHANNEL_WARNINGS = {
    "git-harness: Claude channel parent/publication is unverified",
    "git-harness: Claude MCP transport closed or invalid",
    "installation_changed: configured git-harness is missing or changed; "
    "reinstall the pinned version and rerun config",
}


_RESUME_HISTORY_TOKENS = ("TASK012_CORE_世界", "exact second line", "TASK012_FIXED_REPLY")


def _resume_history_line(line):
    if not _consent_line(line):
        return False
    for token in _RESUME_HISTORY_TOKENS:
        before, found, after = line.partition(token)
        if (
            found
            and len(before) <= 16
            and all(not character.isalnum() for character in before)
            and (not after or after.isspace())
        ):
            return True
    return False


def resume_history_facts(text):
    lines = text.splitlines()
    first, second, reply = _RESUME_HISTORY_TOKENS
    rendered = ["❯ " + first, "  " + second]
    user = any(lines[index : index + 2] == rendered for index in range(len(lines)))
    assistant = any(marker + reply in lines for marker in ("● ", "⏺ "))
    rows = [line for line in lines if _resume_history_line(line)]
    return {
        "at_resume_assertion": True,
        "user_block_match": user,
        "reply_row_match": assistant,
        "exact_match": user and assistant,
        "first_user_token_visible": first in text,
        "second_user_token_visible": second in text,
        "reply_token_visible": reply in text,
        "token_rows": rows
        if len(rows) <= 6 and sum(len(row.encode()) for row in rows) <= 2048
        else None,
    }


def _channel_tag(line):
    if (
        type(line) is not str
        or not line.startswith(_CHANNEL_PREFIX)
        or len(line) > 2047
        or any(character in line for character in "\r\n\0")
    ):
        return None

    def pairs(items):
        value = {}
        for key, number in items:
            if key in value:
                raise ValueError("duplicate tag key")
            value[key] = number
        return value

    try:
        value = json.loads(line[len(_CHANNEL_PREFIX) :], object_pairs_hook=pairs)
        if type(value) is not dict or set(value) not in (
            set(_CHANNEL_SCHEMA),
            set(_CHANNEL_SCHEMA) | {"frames"},
            set(_CHANNEL_SCHEMA) - {"last_file", "last_line"},
            (set(_CHANNEL_SCHEMA) - {"last_file", "last_line"}) | {"frames"},
        ):
            return None
        if any(
            number is not None
            and (type(number) is not int or not 1 <= number <= _CHANNEL_SCHEMA[key])
            for key, number in value.items()
            if key in _CHANNEL_SCHEMA
        ):
            return None
        frames = value.get("frames")
        if frames is not None and (
            type(frames) is not list
            or len(frames) > 64
            or any(
                type(frame) is not list
                or len(frame) != 2
                or type(frame[0]) is not int
                or not 1 <= frame[0] <= 12
                or type(frame[1]) is not int
                or not 1 <= frame[1] <= 1_000_000
                for frame in frames
            )
        ):
            return None
        return value
    except (ValueError, TypeError):
        return None


def _consent_line(line):
    if type(line) is not str or len(line) > 120 or any(character in line for character in "\r\n\0"):
        return False
    try:
        return len(line.encode()) <= 512
    except UnicodeError:
        return False


def _consent_region(lines):
    headers = [index for index, line in enumerate(lines) if line.strip() == _MCP_HEADER]
    footers = [index for index, line in enumerate(lines) if line.strip() == _MCP_FOOTER]
    if len(headers) != 1 or len(footers) != 1 or headers[0] >= footers[0]:
        return []
    region = lines[headers[0] : footers[0] + 1]
    return closed_text_facts({"mcp_consent_region": region}).get("mcp_consent_region", [])


def later_message_snapshot(state):
    """Compare the existing pre-kill cleanup capture; never rejection/input authority."""
    from git_harness.harnesses.claude.composer import _FOOTERS, match_visible

    commands = state.get("cli", [])
    if not commands:
        return None
    command = commands[-1]
    args = command.get("argv", [])
    if (
        len(args) != 2
        or args[0] != "message"
        or type(args[1]) is not str
        or len(args[1]) > 4096
        or command.get("exit") != 5
    ):
        return None
    captured = state.get("cleanup_observation", {})
    text = captured.get("text", {})
    fields = captured.get("fields", {})
    if text.get("exit") != 0 or type(text.get("stdout")) is not str or len(text["stdout"]) > 20000:
        return None
    lines = text["stdout"].splitlines()
    values = dict.fromkeys(("width", "height", "cursor_x", "cursor_y"))
    raw = fields.get("stdout")
    if fields.get("exit") == 0 and type(raw) is str and len(raw) <= 128:
        pieces = raw.rstrip("\n").split("\t")
        if len(pieces) == 7 and all(value.isascii() and value.isdecimal() for value in pieces[3:]):
            width, height, x, y = map(int, pieces[3:])
            if 0 < width <= 10000 and 0 < height <= 10000 and 0 <= x < width and 0 <= y < height:
                values.update(width=width, height=height, cursor_x=x, cursor_y=y)
    values.update(later_than_cli=True, row_count=len(lines))
    for key in (
        "payload_rows_match",
        "cursor_at_payload_end",
        "upper_border_match",
        "lower_border_match",
        "footer_known",
        "exact_match",
        "footer",
        "composer_region",
    ):
        values[key] = None
    if len(lines) == 40 and (values["width"], values["height"]) == (120, 40):
        parts = args[1].split("\n")
        upper = 38 - len(parts) - 1
        if upper >= 0:
            values.update(
                payload_rows_match=lines[upper + 1 : 38]
                == ["❯\u00a0" + parts[0], *["  " + part for part in parts[1:]]],
                cursor_at_payload_end=(values["cursor_x"], values["cursor_y"])
                == (2 + len(parts[-1]), 37),
                upper_border_match=lines[upper] == "─" * 120,
                lower_border_match=lines[38] == "─" * 120,
                footer_known=lines[39] in _FOOTERS,
                exact_match=match_visible(
                    text["stdout"], 120, 40, values["cursor_x"], values["cursor_y"], args[1]
                )
                is not None,
            )
            if values["lower_border_match"] and _consent_line(lines[39]):
                values["footer"] = lines[39]
            borders = [index for index in range(38) if lines[index] == "─" * 120]
            if values["lower_border_match"] and borders:
                region = lines[borders[-1] : 39]
                if (
                    2 <= len(region) <= 16
                    and all(_consent_line(line) for line in region)
                    and sum(len(line.encode()) for line in region) <= 2048
                ):
                    values["composer_region"] = region
    return values


def closed_owned_startup_warning(line):
    """Retain only the existing static metadata refusal, never native values."""
    if type(line) is not str or len(line) > 1024:
        return None
    matched = re.fullmatch(
        r"git-harness: Claude owned startup did not confirm init: "
        r"Claude native metadata cannot be verified "
        r"\(metadata_site=(observe|_budget|_process|_entry|_directory|_read_snapshot):"
        r"([1-9][0-9]{0,6}), metadata_fields=([a-z_,]+), "
        r"metadata_cause=(none|OSError|FileNotFoundError|PermissionError|NotADirectoryError|"
        r"ValueError|JSONDecodeError|TypeError|IndexError|RecursionError|OverflowError|"
        r"GitHarnessError|AccessDenied|NoSuchProcess|ZombieProcess|unknown), "
        r"metadata_errno=(unknown|-?[0-9]{1,4}), "
        r"metadata_entry=(unknown|owner-publication|owner-recheck)\) "
        r"\(init_stage=(metadata|registration)\)",
        line,
    )
    if matched is None:
        return None
    _, number, fields, _, errno, _, _ = matched.groups()
    allowed = {
        "pid",
        "kind",
        "entrypoint",
        "session_id",
        "start",
        "pid_domain",
        "cwd_native",
        "cwd_target",
        "status",
    }
    names = fields.split(",")
    if (
        int(number) > 1_000_000
        or errno != "unknown"
        and not -4096 <= int(errno) <= 4096
        or fields != "unknown"
        and (names != sorted(set(names)) or not set(names) <= allowed)
    ):
        return None
    return line


def _history_facts(facts):
    values = {}
    for key in (
        "history_prior_count",
        "history_current_count",
        "history_new_count",
        "pair_event_count",
        "native_candidate_count",
        "native_candidate_user_count",
        "native_candidate_assistant_count",
        "native_candidate_other_count",
        "native_candidate_uuid_count",
        "native_candidate_unknown_uuid_count",
    ):
        if type(number := facts.get(key)) is int and 0 <= number <= 1_000_000:
            values[key] = number
    for key in (
        "history_prior_unique",
        "history_current_unique",
        "history_prior_retained",
        "history_chronological",
        "pair_first_message",
        "pair_first_user",
        "envelope_payload_once",
        "envelope_prefix_length_match",
        "envelope_suffix_length_match",
        "envelope_prefix_digest_match",
        "envelope_suffix_digest_match",
        "native_candidate_duplicate_uuid",
        "native_candidate_message",
        "native_candidate_user",
        "native_candidate_meta",
        "native_candidate_role_user",
        "native_candidate_content_string",
        "native_candidate_content_nonempty",
        "native_candidate_peer",
        "native_candidate_from_valid",
        "native_candidate_pid_valid",
        "native_candidate_birth_present",
        "native_candidate_birth_string",
        "native_candidate_birth_nonempty",
        "native_candidate_birth_nul_free",
        "native_candidate_birth_ascii",
        "native_candidate_birth_decimal",
        "native_candidate_turn_peer",
        "native_candidate_prompt_system",
        "native_candidate_sidechain",
        "native_candidate_summary",
        "native_candidate_transcript_only",
    ):
        if type(flag := facts.get(key)) is bool:
            values[key] = flag
    return values


def closed_channel_wait(state):
    """Existing controller observations only; never a live-stack or success claim."""
    if type(state) is not dict:
        return {}
    facts = state.get("failure_observation", state.get("observation", {}))
    value = {}
    if type(state.get("stage")) is str and state["stage"] in IMPORTED_STAGES:
        value["stage"] = state["stage"]
    if type(state.get("cleanup_started")) is bool:
        value["cleanup_started"] = state["cleanup_started"]
    if type(facts) is dict:
        text = closed_text_facts(facts)
        observation = {
            key: text[key]
            for key in (
                "cli_check_available",
                "cli_check_status",
                "cli_status",
                "cli_transport",
                "cli_reason",
                "cli_error_code",
                "channel_capture_status",
            )
            if key in text
        }
        for key, maximum in (
            ("wait_call_line", 1_000_000),
            ("selection_error_at_call", 4),
            ("selection_reject_predicate", 7),
            ("selection_error_group", 4),
            ("channel_failure_phase", 6),
            ("channel_failure_site", 10),
            ("channel_failure_type", 8),
        ):
            if type(number := facts.get(key)) is int and 1 <= number <= maximum:
                observation[key] = number
        for key in ("cli_expected_exit", "cli_actual_exit"):
            if type(number := facts.get(key)) is int and -255 <= number <= 255:
                observation[key] = number
        observation.update(_history_facts(facts))
        for key in (
            "selection_observed",
            "selection_missing_file_cause",
            *(
                "controller_" + name + "_step_done"
                for name in ("theme", "key", "security", "trust", "mcp", "dev")
            ),
            *(
                "onboard_" + name + "_visible"
                for name in ("theme", "key", "security", "trust", "mcp", "dev_warning", "shortcuts")
            ),
        ):
            if type(flag := facts.get(key)) is bool:
                observation[key] = flag
        if observation:
            value["observation"] = observation
    if type(state.get("result")) is str and state["result"] in {"failed", "observation-complete"}:
        value["result"] = state["result"]
    if type(state.get("error_type")) is str and state["error_type"] in {
        "AssertionError",
        "RuntimeError",
        "TimeoutError",
        "OSError",
        "ValueError",
        "KeyError",
        "TypeError",
    }:
        value["error_type"] = state["error_type"]
    if type(number := state.get("error_line")) is int and 1 <= number <= 1_000_000:
        value["error_line"] = number
    filename = state.get("error_file")
    if (
        "stage" in value
        and type(filename) is str
        and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,75}\.py", filename)
    ):
        value["error_file"] = filename
    return value


def closed_text_facts(observation):
    """Same privacy contract for the artifact and duplicate stdout projection."""
    values = _history_facts(observation)
    association = observation.get("startup_association")
    if type(association) is dict:
        closed = {}
        for key in ("complete", "launch_present"):
            if type(association.get(key)) is bool:
                closed[key] = association[key]
        for key in (
            "native_count",
            "child_match_count",
            "parent_match_count",
            "home_match_count",
            "cwd_match_count",
            "publication_present_count",
        ):
            if type(association.get(key)) is int and 0 <= association[key] <= 256:
                closed[key] = association[key]
        if closed:
            values["startup_association"] = closed
    warning = closed_owned_startup_warning(observation.get("retained_owned_startup_warning"))
    if warning is not None:
        values["retained_owned_startup_warning"] = warning
    for key, allowed in (
        ("cli_status", _CLI_STATUSES),
        ("cli_transport", _CLI_TRANSPORTS),
        ("cli_reason", _CLI_REASONS),
        ("cli_error_code", _CLI_ERROR_CODES),
        ("cli_check_status", {"idle", "busy", "waiting", "offline", "unknown"}),
        ("cli_check_available", {"true", "false", "unknown"}),
        ("timer_child_log_status", _TIMER_LOG_STATUSES),
        ("timer_child_error_code", _CLI_ERROR_CODES),
        ("timer_child_reason", _CLI_REASONS),
        (
            "channel_capture_status",
            {"missing", "empty", "invalid", "duplicate", "tag-found", "unavailable"},
        ),
    ):
        value = observation.get(key)
        if type(value) is str and value in allowed:
            values[key] = value
    pane = observation.get("pane_query")
    if type(pane) is dict and type(pane.get("fields")) is list and len(pane["fields"]) == 9:
        signals = {
            "",
            "HUP",
            "INT",
            "QUIT",
            "ILL",
            "ABRT",
            "FPE",
            "KILL",
            "SEGV",
            "PIPE",
            "ALRM",
            "TERM",
            "BUS",
            "TRAP",
            "STOP",
            "TSTP",
            "CONT",
            "CHLD",
            "USR1",
            "USR2",
        }
        fields = [
            field
            if type(field) is str
            and (
                field == ""
                or index < 8
                and len(field) <= 20
                and field.isascii()
                and field.isdecimal()
                or index == 8
                and field.removeprefix("SIG") in signals
            )
            else None
            for index, field in enumerate(pane["fields"])
        ]
        query = pane.get("query_stdout")
        raw = "\t".join(fields) if all(type(field) is str for field in fields) else None
        values["pane_query"] = {
            "fields": fields,
            "query_stdout": query if raw is not None and query in (raw, raw + "\n") else None,
            "caller_file": pane.get("caller_file")
            if type(pane.get("caller_file")) is str
            and pane["caller_file"] in {"controller.py", "import_controller.py"}
            else None,
            "caller_line": pane.get("caller_line")
            if type(pane.get("caller_line")) is int and 1 <= pane["caller_line"] <= 1_000_000
            else None,
        }
    region = observation.get("mcp_consent_region")
    if (
        type(region) is list
        and 2 <= len(region) <= 16
        and type(region[0]) is str
        and region[0].strip() == _MCP_HEADER
        and type(region[-1]) is str
        and region[-1].strip() == _MCP_FOOTER
        and all(_consent_line(line) for line in region)
        and sum(line.strip() == _MCP_HEADER for line in region) == 1
        and sum(line.strip() == _MCP_FOOTER for line in region) == 1
        and sum(len(line.encode()) for line in region) <= 2048
    ):
        values["mcp_consent_region"] = region
    snapshot = observation.get("cli_later_snapshot")
    numbers = {
        "width": (1, 10000),
        "height": (1, 10000),
        "cursor_x": (0, 9999),
        "cursor_y": (0, 9999),
        "row_count": (0, 20000),
    }
    flags = {
        "payload_rows_match",
        "cursor_at_payload_end",
        "upper_border_match",
        "lower_border_match",
        "footer_known",
        "exact_match",
    }
    if (
        type(snapshot) is dict
        and set(snapshot) == set(numbers) | flags | {"later_than_cli", "footer", "composer_region"}
        and snapshot["later_than_cli"] is True
        and all(
            snapshot[key] is None or type(snapshot[key]) is int and low <= snapshot[key] <= high
            for key, (low, high) in numbers.items()
        )
        and all(snapshot[key] is None or type(snapshot[key]) is bool for key in flags)
        and (
            all(snapshot[key] is None for key in ("width", "height", "cursor_x", "cursor_y"))
            or all(
                type(snapshot[key]) is int for key in ("width", "height", "cursor_x", "cursor_y")
            )
            and snapshot["cursor_x"] < snapshot["width"]
            and snapshot["cursor_y"] < snapshot["height"]
        )
        and (
            snapshot["footer"] is None
            or snapshot["lower_border_match"] is True
            and snapshot["width"] == 120
            and snapshot["height"] == 40
            and snapshot["row_count"] == 40
            and _consent_line(snapshot["footer"])
        )
        and (
            snapshot["composer_region"] is None
            or type(snapshot["composer_region"]) is list
            and 2 <= len(snapshot["composer_region"]) <= 16
            and snapshot["width"] == 120
            and snapshot["height"] == snapshot["row_count"] == 40
            and snapshot["lower_border_match"] is True
            and snapshot["composer_region"][0] == snapshot["composer_region"][-1] == "─" * 120
            and all(_consent_line(line) for line in snapshot["composer_region"])
            and sum(len(line.encode()) for line in snapshot["composer_region"]) <= 2048
        )
    ):
        values["cli_later_snapshot"] = snapshot
    history = observation.get("resume_history")
    history_flags = {
        "user_block_match",
        "reply_row_match",
        "exact_match",
        "first_user_token_visible",
        "second_user_token_visible",
        "reply_token_visible",
    }
    if (
        type(history) is dict
        and set(history) == history_flags | {"at_resume_assertion", "token_rows"}
        and history["at_resume_assertion"] is True
        and all(type(history[key]) is bool for key in history_flags)
        and history["exact_match"] == (history["user_block_match"] and history["reply_row_match"])
        and (
            history["token_rows"] is None
            or type(history["token_rows"]) is list
            and len(history["token_rows"]) <= 6
            and all(_resume_history_line(line) for line in history["token_rows"])
            and sum(len(line.encode()) for line in history["token_rows"]) <= 2048
        )
    ):
        values["resume_history"] = history
    lines = observation.get("channel_helper_lines")
    if (
        type(lines) is list
        and len(lines) <= 4
        and all(
            type(line) is str and (line in _CHANNEL_WARNINGS or _channel_tag(line) is not None)
            for line in lines
        )
    ):
        values["channel_helper_lines"] = lines
    return values


def _cli_text(result, target):
    matches = []
    for text in (result.stdout, result.stderr):
        if type(text) is not str or len(text) > 65536:
            continue
        for line in text.splitlines():
            for status in _CLI_STATUSES:
                for transport in _CLI_TRANSPORTS:
                    prefix = (
                        f"{target}: {transport} accepted: "
                        if status == "accepted"
                        else f"{status}: {target} via {transport}: "
                    )
                    if line.startswith(prefix) and line[len(prefix) :] in _CLI_REASONS:
                        matches.append(
                            dict(
                                cli_status=status,
                                cli_transport=transport,
                                cli_reason=line[len(prefix) :],
                            )
                        )
            for code in _CLI_ERROR_CODES:
                if line.startswith(code + ": "):
                    row = {"cli_error_code": code}
                    if line[len(code) + 2 :] in _CLI_REASONS:
                        row["cli_reason"] = line[len(code) + 2 :]
                    matches.append(row)
    return matches[0] if len(matches) == 1 else {}


def observe(state, **values):
    if sys.platform != "darwin":
        return
    with suppress(Exception):
        state.setdefault("failure_observation", {}).update(values)


def timer_failure_facts(path):
    """One known private timer log; retain only existing fixed CLI errors."""
    facts = dict(
        timer_child_log_status="unavailable", timer_child_error_code=None, timer_child_reason=None
    )
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        try:
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode):
                facts["timer_child_log_status"] = "invalid"
                return facts
            if info.st_size > 65536:
                facts["timer_child_log_status"] = "oversize"
                return facts
            raw = os.pread(descriptor, info.st_size, 0)
            if len(raw) != info.st_size:
                facts["timer_child_log_status"] = "invalid"
                return facts
        finally:
            os.close(descriptor)
        if not raw:
            facts["timer_child_log_status"] = "empty"
            return facts
        values = _cli_text(subprocess.CompletedProcess([], 1, "", raw.decode("utf-8")), "")
        code = values.get("cli_error_code")
        facts["timer_child_log_status"] = "error-found" if code is not None else "unknown"
        if code is not None:
            facts["timer_child_error_code"] = code
            facts["timer_child_reason"] = values.get("cli_reason")
        return facts
    except FileNotFoundError:
        facts["timer_child_log_status"] = "missing"
        return facts
    except (OSError, ValueError, TypeError):
        return facts


def channel_failure_facts(path):
    """One known private stderr snapshot; unknown/conflicting tags stay unknown."""
    schema = _CHANNEL_SCHEMA
    facts = {"channel_failure_" + key: None for key in schema}
    facts.update(channel_capture_status="unavailable", channel_helper_lines=[])
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        try:
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode) or info.st_size > 1024 * 1024:
                facts["channel_capture_status"] = "invalid"
                return facts
            raw = os.pread(descriptor, info.st_size, 0)
            if len(raw) != info.st_size:
                facts["channel_capture_status"] = "invalid"
                return facts
        finally:
            os.close(descriptor)
        if not raw:
            facts["channel_capture_status"] = "empty"
            return facts
        prefix = _CHANNEL_PREFIX.encode()
        tags = [line for line in raw.splitlines(keepends=True) if line.startswith(prefix)]
        for line in raw.splitlines():
            with suppress(UnicodeError):
                text = line.decode()
                if text in _CHANNEL_WARNINGS or _channel_tag(text) is not None:
                    facts["channel_helper_lines"] = (facts["channel_helper_lines"] + [text])[-4:]
        facts["channel_capture_status"] = "duplicate" if len(tags) > 1 else "invalid"
        if len(tags) != 1 or not tags[0].endswith(b"\n") or len(tags[0]) > 2048:
            return facts
        value = _channel_tag(tags[0].decode().removesuffix("\n"))
        if value is None:
            return facts
        facts.update({"channel_failure_" + key: value.get(key) for key in schema})
        facts["channel_capture_status"] = "tag-found"
        return facts
    except FileNotFoundError:
        facts["channel_capture_status"] = "missing"
        return facts
    except (OSError, ValueError, TypeError):
        return facts


def _command_facts(command):
    facts = dict(command_kind=None, operation=None)
    if (
        type(command) is list
        and 1 <= len(command) <= 128
        and all(type(item) is str for item in command)
    ):
        if command[0] == "tmux":
            index = 1
            if len(command) > index and command[index] == "-u":
                index += 1
            if len(command) > index and command[index] == "-N":
                index += 1
            if len(command) > index + 2 and command[index] == "-S":
                facts["command_kind"] = 1
                operation = command[index + 2]
                if command[index + 2 : index + 4] == ["-f", "/dev/null"]:
                    operation = command[index + 4] if len(command) > index + 4 else None
                if type(operation) is str:
                    facts["operation"] = {
                        "display-message": 1,
                        "capture-pane": 2,
                        "send-keys": 3,
                        "load-buffer": 4,
                        "paste-buffer": 5,
                        "new-session": 6,
                        "kill-server": 7,
                        "list-clients": 8,
                        "set-option": 9,
                        "detach-client": 10,
                        "set-window-option": 11,
                    }.get(operation)
        elif len(command) >= 6 and command[:5] == [sys.executable, "-I", "-B", "-m", "git_harness"]:
            facts["command_kind"] = 2
            facts["operation"] = {
                "config": 1,
                "prime": 2,
                "check": 3,
                "message": 4,
                "sync": 5,
                "stop": 6,
                "watcher": 7,
                "timer": 8,
            }.get(command[5])
        elif (
            len(command) == 6
            and command[:3] == [sys.executable, "-I", "-B"]
            and Path(command[3]).name == "channel_controller.py"
        ):
            facts.update(command_kind=3, operation=3)
    return facts


def observe_cli(state, arguments, expected, actual, *, target=None, result=None):
    def record(**values):
        with suppress(Exception):
            state.setdefault("failure_observation", {}).update(values)

    facts = {"cli_" + key: value for key, value in _command_facts(arguments).items()}
    for key, value in (("cli_expected_exit", expected), ("cli_actual_exit", actual)):
        facts[key] = value if type(value) is int and -255 <= value <= 255 else None
    # Clear prior CLI text facts so the projection describes this actual call.
    with suppress(Exception):
        for key in (
            "cli_status",
            "cli_transport",
            "cli_reason",
            "cli_error_code",
            "cli_check_status",
            "cli_check_available",
        ):
            state.get("failure_observation", {}).pop(key, None)
    record(**facts)
    if target is not None and result is not None:
        with suppress(Exception):
            record(**_cli_text(result, str(target)))
        if (
            arguments[5:6] == ["check"]
            and type(result.stdout) is str
            and len(result.stdout) <= 65536
        ):
            with suppress(ValueError, TypeError, KeyError):
                check = json.loads(result.stdout)
                if type(check) is dict:
                    status = check.get("status")
                    available = check["available"]
                    if type(status) is str and status in {
                        "idle",
                        "busy",
                        "waiting",
                        "offline",
                        "unknown",
                    }:
                        record(cli_check_status=status)
                    if available is None or type(available) is bool:
                        record(
                            cli_check_available=(
                                "unknown" if available is None else str(available).lower()
                            ),
                        )


def observe_timeout(state, error):
    """Closed facts from an ALREADY caught timeout; never argv/path/output dumps."""
    if sys.platform != "darwin" or not isinstance(error, subprocess.TimeoutExpired):
        return
    facts = dict.fromkeys(
        (
            "timeout_command_kind",
            "timeout_operation",
            "timeout_limit_ms",
            "timeout_caller_file",
            "timeout_caller_line",
        )
    )
    timeout = error.timeout
    if type(timeout) in {int, float} and 0 < timeout <= 1000 and math.isfinite(timeout):
        facts["timeout_limit_ms"] = math.ceil(timeout * 1000)
    facts.update({"timeout_" + key: value for key, value in _command_facts(error.cmd).items()})
    frame = error.__traceback__
    for _ in range(64):
        if frame is None:
            break
        kind = {
            "controller.py": 1,
            "import_controller.py": 2,
            "channel_controller.py": 3,
            "channel_capsule.py": 4,
        }.get(Path(frame.tb_frame.f_code.co_filename).name)
        if kind is not None and 1 <= frame.tb_lineno <= 1_000_000:
            facts["timeout_caller_file"] = kind
            facts["timeout_caller_line"] = frame.tb_lineno
        frame = frame.tb_next
    if frame is not None:  # A truncated stack cannot identify its nearest caller.
        facts["timeout_caller_file"] = facts["timeout_caller_line"] = None
    observe(state, **facts)


def frame_facts(text):
    if sys.platform != "darwin":
        return {}
    facts = {
        key: None
        for key in (
            "frame_theme_visible",
            "frame_key_visible",
            "frame_security_visible",
            "frame_trust_visible",
            "frame_mcp_visible",
            "frame_dev_visible",
            "frame_owned_warning",
            "frame_channel_warning",
            "frame_transport_warning",
            "composer_prompt_form",
            "composer_lower_form",
            "composer_prompt_length",
            "composer_lower_length",
        )
    }
    if not isinstance(text, str) or not text:
        return facts
    compact = "".join(text.split())
    for key, label in (
        ("frame_theme_visible", "Choosethetextstyle"),
        ("frame_key_visible", "DoyouwanttousethisAPIkey?"),
        ("frame_security_visible", "Securitynotes:"),
        ("frame_trust_visible", "Accessingworkspace:"),
        ("frame_mcp_visible", "NewMCPserverfoundinthisproject:"),
        ("frame_dev_visible", "WARNING:Loadingdevelopmentchannels"),
    ):
        facts[key] = label in compact
    facts["frame_trust_visible"] |= "Trustthisfolder?" in compact
    for key, label in (
        ("frame_owned_warning", "git-harness: Claude owned startup did not confirm init"),
        ("frame_channel_warning", "git-harness: Claude channel parent/publication is unverified"),
        ("frame_transport_warning", "git-harness: Claude MCP transport closed or invalid"),
    ):
        facts[key] = label in text
    lines = text.splitlines()
    if len(lines) == 40:
        prompt, lower = lines[37:39]
        facts["composer_prompt_form"] = {"❯\u00a0": 1, "❯ ": 2, "❯": 3, "": 4}.get(prompt)
        from git_harness.harnesses.claude.composer import _FOOTERS

        facts["composer_lower_form"] = (
            1
            if lower == "─" * 120
            else 2
            if not lower.strip()
            else (3 if lower in _FOOTERS else None)
        )
        if len(prompt) <= 120:
            facts["composer_prompt_length"] = len(prompt)
        if len(lower) <= 120:
            facts["composer_lower_length"] = len(lower)
    return facts


def metadata_facts(home, pid, sid, cwd):
    """At most one known file read; unavailable identity means zero filesystem calls."""
    facts = {
        key: None
        for key in (
            "native_metadata_present",
            "native_metadata_regular",
            "native_metadata_size_ok",
            "native_metadata_object",
            "native_metadata_types_ok",
            "native_metadata_error_group",
            "native_metadata_missing_cause",
            "native_metadata_pid_match",
            "native_metadata_sid_match",
            "native_metadata_cwd_match",
            "native_metadata_version_match",
            "native_metadata_kind_match",
            "native_metadata_entrypoint_match",
            "native_metadata_status",
            "native_metadata_domain_match",
            "native_metadata_start_grammar",
        )
    }
    facts.update(
        native_metadata_pid_known=type(pid) is int and pid > 0,
        native_metadata_sid_known=isinstance(sid, str) and bool(sid),
        native_metadata_read=False,
    )
    if not facts["native_metadata_pid_known"] or not facts["native_metadata_sid_known"]:
        return facts
    try:
        facts["native_metadata_read"] = True
        descriptor = os.open(
            Path(home) / "sessions" / f"{pid}.json",
            os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW,
        )
        try:
            facts["native_metadata_present"] = True
            info = os.fstat(descriptor)
            facts["native_metadata_regular"] = stat.S_ISREG(info.st_mode)
            if not facts["native_metadata_regular"]:
                return facts
            facts["native_metadata_size_ok"] = info.st_size <= 65536
            if not facts["native_metadata_size_ok"]:
                return facts
            raw = os.read(descriptor, 65537)
            if len(raw) > 65536:
                facts["native_metadata_size_ok"] = False
                return facts
            record = _json(raw)
            facts["native_metadata_object"] = type(record) is dict
            if not facts["native_metadata_object"]:
                return facts
            facts["native_metadata_types_ok"] = all(
                type(record.get(key)) is kind
                for key, kind in (
                    ("pid", int),
                    ("sessionId", str),
                    ("cwd", str),
                    ("version", str),
                    ("kind", str),
                    ("entrypoint", str),
                    ("status", str),
                    ("pidDomain", str),
                    ("procStart", str),
                )
            )
            for key, field, expected in (
                ("native_metadata_pid_match", "pid", pid),
                ("native_metadata_sid_match", "sessionId", sid),
                ("native_metadata_cwd_match", "cwd", str(cwd)),
                ("native_metadata_version_match", "version", metadata.VERSION),
                ("native_metadata_kind_match", "kind", "interactive"),
                ("native_metadata_entrypoint_match", "entrypoint", "cli"),
                ("native_metadata_domain_match", "pidDomain", "darwin"),
            ):
                if field in record:
                    facts[key] = type(record[field]) is type(expected) and record[field] == expected
            status = record.get("status")
            facts["native_metadata_status"] = (
                1 if status == "idle" else 2 if status == "busy" else None
            )
            # Retain the old closed diagnostic key as unknown. Native token
            # grammar is no longer product identity; do not query another source.
        finally:
            os.close(descriptor)
    except FileNotFoundError:
        facts.update(
            native_metadata_present=False,
            native_metadata_error_group=1,
            native_metadata_missing_cause=True,
        )
    except OSError:
        facts["native_metadata_error_group"] = 1
    except (ValueError, UnicodeError, TypeError, KeyError, RecursionError):
        facts["native_metadata_error_group"] = 2
    return facts
