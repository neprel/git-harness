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
}
_CLI_STATUSES = {"accepted", "unavailable", "unsupported", "deferred", "uncertain"}
_CLI_TRANSPORTS = {"native", "tmux", "none"}
_CLI_ERROR_CODES = {
    "uncertain_owner",
    "history_conflict",
    "invalid_environment",
    "invalid_registration",
    "lock_timeout",
}
_MCP_HEADER = "New MCP server found in this project: git-harness"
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
        if len(line.encode()) > 256:
            return False
    except UnicodeError:
        return False
    stripped = line.strip()
    if stripped == _MCP_HEADER:
        return True
    fragments = set()
    for option in _MCP_OPTIONS:
        words = option.split()
        fragments.update(
            " ".join(words[start:end])
            for start in range(len(words))
            for end in range(start + 1, len(words) + 1)
        )
    for index in range(min(8, len(stripped)) + 1):
        if (
            re.fullmatch(r"[ \t\u00a0❯›>]*(?:[123][.)]?)?[ \t\u00a0❯›>]*", stripped[:index])
            and " ".join(stripped[index:].split()) in fragments
        ):
            return True
    tokens = re.findall(r"\w+|[^\w\s]", stripped)
    return (
        bool(set(tokens) & {"Enter", "Esc", "Escape"})
        and len(tokens) <= 18
        and set(tokens)
        <= {
            "Press",
            "Enter",
            "Esc",
            "Escape",
            "to",
            "select",
            "confirm",
            "cancel",
            "↑",
            "↓",
            "←",
            "→",
            "/",
            "·",
            ",",
            ".",
        }
    )


def _consent_region(lines):
    headers = [index for index, line in enumerate(lines) if line.strip() == _MCP_HEADER]
    if len(headers) != 1:
        return []
    region = []
    for line in lines[headers[0] :]:
        if _consent_line(line):
            if (
                len(region) == 8
                or sum(len(row.encode()) for row in region) + len(line.encode()) > 1024
            ):
                break
            region.append(line)
            if re.search(r"\b(?:Enter|Esc|Escape)\b", line):
                break
    return region


def closed_text_facts(observation):
    """Same privacy contract for the artifact and duplicate stdout projection."""
    values = {}
    for key, allowed in (
        ("cli_status", _CLI_STATUSES),
        ("cli_transport", _CLI_TRANSPORTS),
        ("cli_reason", _CLI_REASONS),
        ("cli_error_code", _CLI_ERROR_CODES),
        (
            "channel_capture_status",
            {"missing", "empty", "invalid", "duplicate", "tag-found", "unavailable"},
        ),
    ):
        value = observation.get(key)
        if type(value) is str and value in allowed:
            values[key] = value
    region = observation.get("mcp_consent_region")
    if (
        type(region) is list
        and 1 <= len(region) <= 8
        and type(region[0]) is str
        and region[0].strip() == _MCP_HEADER
        and all(_consent_line(line) for line in region)
        and sum(len(line.encode()) for line in region) <= 1024
    ):
        values["mcp_consent_region"] = region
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
        facts.update({"channel_failure_" + key: value[key] for key in schema})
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
            index = 2 if len(command) > 1 and command[1] == "-N" else 1
            if len(command) > index + 2 and command[index] == "-S":
                facts["command_kind"] = 1
                operation = command[index + 2]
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
    return facts


def observe_cli(state, arguments, expected, actual, *, target=None, result=None):
    if sys.platform != "darwin":
        return
    facts = {"cli_" + key: value for key, value in _command_facts(arguments).items()}
    for key, value in (("cli_expected_exit", expected), ("cli_actual_exit", actual)):
        facts[key] = value if type(value) is int and -255 <= value <= 255 else None
    observe(state, **facts)
    if target is not None and result is not None:
        with suppress(Exception):
            observe(state, **_cli_text(result, str(target)))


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
        kind = {"controller.py": 1, "import_controller.py": 2, "channel_controller.py": 3}.get(
            Path(frame.tb_frame.f_code.co_filename).name
        )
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
            if "procStart" in record:
                facts["native_metadata_start_grammar"] = metadata.valid_proc_start(
                    record["procStart"]
                )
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
