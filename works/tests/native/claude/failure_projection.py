"""Optional failed-case facts only; never Native identity or input authority."""

import math
import os
import stat
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

from git_harness.harnesses.claude import metadata
from git_harness.harnesses.claude.history import _json


def observe(state, **values):
    if sys.platform != "darwin":
        return
    with suppress(Exception):
        state.setdefault("failure_observation", {}).update(values)


def channel_failure_facts(path):
    """One known private stderr snapshot; unknown/conflicting tags stay unknown."""
    schema = {
        "phase": 6,
        "type": 8,
        "site": 10,
        "last_callback": 2,
        "last_type": 8,
        "code": 4,
        "file": 12,
        "line": 1_000_000,
    }
    facts = {"channel_failure_" + key: None for key in schema}
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        try:
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode) or info.st_size > 1024 * 1024:
                return facts
            raw = os.pread(descriptor, info.st_size, 0)
            if len(raw) != info.st_size:
                return facts
        finally:
            os.close(descriptor)
        prefix = b"git-harness: Claude channel failure "
        tags = [line for line in raw.splitlines(keepends=True) if line.startswith(prefix)]
        if len(tags) != 1 or not tags[0].endswith(b"\n") or len(tags[0]) > 256:
            return facts
        value = _json(tags[0][len(prefix) :])
        if type(value) is not dict or set(value) != set(schema):
            return facts
        if any(
            number is not None and (type(number) is not int or not 1 <= number <= schema[key])
            for key, number in value.items()
        ):
            return facts
        return {"channel_failure_" + key: value[key] for key in schema}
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


def observe_cli(state, arguments, expected, actual):
    if sys.platform != "darwin":
        return
    facts = {"cli_" + key: value for key, value in _command_facts(arguments).items()}
    for key, value in (("cli_expected_exit", expected), ("cli_actual_exit", actual)):
        facts[key] = value if type(value) is int and -255 <= value <= 255 else None
    observe(state, **facts)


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
