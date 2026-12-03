"""Optional failed-case facts only; never Native identity or input authority."""

import os
import stat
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
