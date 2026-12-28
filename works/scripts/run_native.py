"""Explicit repository-only native entry point; no implicit clients or inference.

Run from works/: uv run --locked python scripts/run_native.py --isolation-only
For resolved latest version gates: --manifest PATH --client NAME (provision first).
Linux uses private namespaces; macOS uses inherited sandbox confinement.
Unavailable confinement means failure before any client starts.
"""

import argparse
import hashlib
import json
import math
import os
import platform
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from contextlib import suppress
from pathlib import Path
from types import SimpleNamespace

import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.native.claude.channel_fixture import HTTP_FACTS  # noqa: E402
from tests.native.claude.failure_projection import closed_text_facts  # noqa: E402
from tests.support.native_isolation import (  # noqa: E402
    FAILURE_REPORT_LIMIT,
    IsolationUnavailable,
    confinement_command,
    enable_loopback,
    verify_isolation,
)
from tests.support.workspace import Processes, Workspace  # noqa: E402


def retain_private_evidence(directory, destination):
    """Archive evidence bytes and links; ephemeral endpoints have no archive bytes."""
    omitted = 0

    def endpoints(parent, names):
        nonlocal omitted
        skipped = []
        for name in names:
            mode = Path(parent, name).lstat().st_mode
            if not (stat.S_ISREG(mode) or stat.S_ISDIR(mode) or stat.S_ISLNK(mode)):
                skipped.append(name)
        omitted += len(skipped)
        return skipped

    try:
        shutil.copytree(directory, destination, symlinks=True, ignore=endpoints)
    except OSError as error:
        # The functional JSON/JUnit already records the primary failure. Keep
        # partial evidence and make retention failure visible without replacing it.
        print(f"native evidence retention incomplete: {type(error).__name__}", file=sys.stderr)
    else:
        if omitted:
            print(
                f"native evidence retention: omitted {omitted} non-regular endpoints",
                file=sys.stderr,
            )


CLIENT_REPORT_FIELDS = (
    "version",
    "sha256",
    "lock_sha256",
    "archive_sha256",
    "source",
    "package",
    "release_tag",
    "platform",
    "architecture",
)


REPORT_ITEMS = 11
OBSERVATION_REPORT_LIMIT = 2048
DIAGNOSTIC_TEXT_LIMIT = 2 * 1024**2
DIAGNOSTIC_REPORT_LIMIT = 6 * DIAGNOSTIC_TEXT_LIMIT + 1024
_COMPLETED_PARTS = ("failure_facts", "observations", "diagnostics", "case_watchdog")
_COMPLETED_META = {
    "tests",
    "failures",
    "errors",
    "skipped",
    "client",
    "suite",
    "exit",
    "platform",
    "architecture",
    "os_release",
    "pin",
    "node",
}
# Residual metadata and the optional watchdog each have the existing record budget.
# Compact arrays/members and the final newline contribute exactly 90 further bytes.
COMPLETED_REPORT_LIMIT = (
    2 * FAILURE_REPORT_LIMIT
    + REPORT_ITEMS * FAILURE_REPORT_LIMIT
    + REPORT_ITEMS * OBSERVATION_REPORT_LIMIT
    + DIAGNOSTIC_REPORT_LIMIT
    + 2 * (2 + REPORT_ITEMS - 1)
    + sum(len(json.dumps(key).encode()) + 2 for key in _COMPLETED_PARTS)
    + 1
)


def _report_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode(
        "utf-8"
    )


def _valid_cycle_diagnostic(value):
    if type(value) is not dict:
        return False
    status = value.get("status")
    if status in {"missing", "unavailable", "overbound"} and set(value) == {"status"}:
        return True
    if (
        status not in {"captured", "incomplete"}
        or set(value)
        != {"status", "bytes", "sha256", "text", "text_bytes", "text_sha256", "redacted"}
        or type(value["text"]) is not str
        or type(value["bytes"]) is not int
        or not 0 <= value["bytes"] <= DIAGNOSTIC_TEXT_LIMIT
        or type(value["text_bytes"]) is not int
        or type(value["redacted"]) is not bool
        or type(value["sha256"]) is not str
        or len(value["sha256"]) != 64
        or any(c not in "0123456789abcdef" for c in value["sha256"])
    ):
        return False
    try:
        text = value["text"].encode("utf-8")
    except UnicodeError:
        return False
    return (
        len(text) <= DIAGNOSTIC_TEXT_LIMIT
        and len(text) == value["text_bytes"]
        and hashlib.sha256(text).hexdigest() == value["text_sha256"]
        and (
            value["redacted"]
            or value["bytes"] == len(text)
            and value["sha256"] == value["text_sha256"]
        )
    )


def cycle_diagnostics(directory):
    """Project one bounded controlled log, separately from closed failure facts."""
    try:
        paths = {
            path.parent.resolve() / path.name
            for path in Path(directory).glob("*/cycle-evidence/observations/diagnostics.json")
        }
        if not paths:
            return {"status": "missing"}
        if len(paths) != 1:
            return {"status": "unavailable"}
        flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
        with os.fdopen(os.open(paths.pop(), flags), "rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                return {"status": "unavailable"}
            raw = stream.read(DIAGNOSTIC_REPORT_LIMIT + 1)
        if len(raw) > DIAGNOSTIC_REPORT_LIMIT:
            return {"status": "overbound"}
        value = json.loads(raw)
        return value if _valid_cycle_diagnostic(value) else {"status": "unavailable"}
    except (OSError, ValueError, UnicodeError, TypeError, RecursionError):
        return {"status": "unavailable"}


def completed_report_bytes(report, client, suite):
    """The one encoded contract for an own completed result, never for progress."""
    invalid = "native completed report violates its encoded contract"
    if type(report) is not dict or type(client) is not str or type(suite) is not str:
        raise ValueError(invalid)
    metadata = {key: value for key, value in report.items() if key not in _COMPLETED_PARTS}
    expected_meta = (
        _COMPLETED_META
        | ({"clients"} if suite == "cycle" else set())
        | ({"outer_interruption"} if "outer_interruption" in report else set())
    )
    expected_parts = {"failure_facts", "observations"} | (
        {"diagnostics"} if suite == "cycle" else set()
    )
    if (
        set(metadata) != expected_meta
        or set(report) - set(metadata) - {"case_watchdog"} != expected_parts
        or report["client"] != client
        or report["suite"] != suite
        or any(
            type(report[key]) is not int or report[key] < 0
            for key in ("tests", "failures", "errors", "skipped")
        )
        or type(report["exit"]) is not int
        or not -255 <= report["exit"] <= 255
        or any(type(report[key]) is not str for key in ("platform", "architecture", "os_release"))
        or any(type(report[key]) is not dict for key in ("pin", "node"))
        or suite == "cycle"
        and type(report["clients"]) is not dict
    ):
        raise ValueError(invalid)
    if "outer_interruption" in report:
        interruption = report["outer_interruption"]
        required = {
            "client",
            "suite",
            "exit",
            "platform",
            "architecture",
            "error_scope",
            "error_type",
            "interrupted_signal",
        }
        if (
            type(interruption) is not dict
            or not required <= set(interruption)
            or set(interruption) - required - {"phase", "pin", "progress", "inner_progress"}
            or interruption["client"] != client
            or interruption["suite"] != suite
            or interruption["error_type"] != "NativeInterrupted"
            or interruption["error_scope"] not in ("inner_entrypoint", "outer_runner")
            or any(type(interruption[key]) is not str for key in ("platform", "architecture"))
            or type(interruption["interrupted_signal"]) is not int
            or not 0 < interruption["interrupted_signal"] < 128
            or type(interruption["exit"]) is not int
            or interruption["exit"] != 128 + interruption["interrupted_signal"]
        ):
            raise ValueError(invalid)
    try:
        if len(_report_json(metadata)) > FAILURE_REPORT_LIMIT:
            raise ValueError(invalid)
        for key, limit in (
            ("failure_facts", FAILURE_REPORT_LIMIT),
            ("observations", OBSERVATION_REPORT_LIMIT),
        ):
            values = report[key]
            if (
                type(values) is not list
                or len(values) > REPORT_ITEMS
                or any(
                    type(value) is not dict or len(_report_json(value)) > limit for value in values
                )
            ):
                raise ValueError(invalid)
        if suite == "cycle" and (
            not _valid_cycle_diagnostic(report["diagnostics"])
            or len(_report_json(report["diagnostics"])) > DIAGNOSTIC_REPORT_LIMIT
        ):
            raise ValueError(invalid)
        if "case_watchdog" in report:
            watchdog = report["case_watchdog"]
            required = {"exit", "error_type", "captured_cleanup_complete"}
            if (
                type(watchdog) is not dict
                or not required <= set(watchdog)
                or set(watchdog) - required - {"timeout_seconds"}
                or type(watchdog["exit"]) is not int
                or not -255 <= watchdog["exit"] <= 255
                or type(watchdog["error_type"]) is not str
                or not watchdog["error_type"].isascii()
                or not watchdog["error_type"].isidentifier()
                or len(watchdog["error_type"]) > 80
                or type(watchdog["captured_cleanup_complete"]) is not bool
                or "timeout_seconds" in watchdog
                and (
                    type(watchdog["timeout_seconds"]) not in (int, float)
                    or watchdog["timeout_seconds"] <= 0
                )
                or len(_report_json(watchdog)) > FAILURE_REPORT_LIMIT
            ):
                raise ValueError(invalid)
        encoded = _report_json(report) + b"\n"
    except (TypeError, UnicodeError, RecursionError, OverflowError) as error:
        raise ValueError(invalid) from error
    if len(encoded) > COMPLETED_REPORT_LIMIT:
        raise ValueError(invalid)
    return encoded


def write_completed_report(path, report, client, suite):
    """Reuse the existing report temporary/replace path with the shared encoding."""
    encoded = completed_report_bytes(report, client, suite)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".incomplete.tmp")
    temporary.write_bytes(encoded)
    temporary.replace(path)


def codex_manifest_pin(manifest):
    """Existing provisioned identity, not a client invocation or process observation."""
    if manifest is None:
        return {}
    try:
        record = json.loads(Path(manifest).read_text())["clients"]["codex"]
        if not (
            type(record) is dict
            and type(record.get("version")) is str
            and re.fullmatch(
                r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.-]{1,64})?", record["version"]
            )
            and type(record.get("sha256")) is str
            and re.fullmatch(r"[0-9a-f]{64}", record["sha256"])
        ):
            return {}
        pin = {key: record[key] for key in ("version", "sha256")}
        for key in ("lock_sha256", "archive_sha256"):
            if type(record.get(key)) is str and re.fullmatch(r"[0-9a-f]{64}", record[key]):
                pin[key] = record[key]
        for key, allowed in (
            ("platform", {"darwin", "linux"}),
            ("architecture", {"x86_64", "aarch64", "arm64"}),
        ):
            if type(record.get(key)) is str and record[key] in allowed:
                pin[key] = record[key]
        return pin
    except (OSError, ValueError, TypeError, KeyError):
        return {}


def closed_cycle_primary(controller):
    """Existing closed failure fields for the two explicit MCP integration nodes."""
    if type(controller) is not dict:
        return {}
    facts = {}
    kind = controller.get("error_type")
    if type(kind) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,63}", kind):
        facts["error_type"] = kind
    frames = controller.get("frames")
    frame = frames[-1] if type(frames) is list and frames and type(frames[-1]) is dict else {}
    filename = controller.get("error_file", frame.get("file"))
    line = controller.get("error_line", frame.get("line"))
    if type(filename) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,75}\.py", filename):
        facts["error_file"] = filename
    if type(line) is int and 0 < line <= 1_000_000:
        facts["error_line"] = line
    return facts


def progress_phases(case):
    if case in ("antigravity-checkpoint", "antigravity-delivery"):
        phases = {
            "configure-primary",
            "seed-primary",
            "nested-checkpoint",
            "prepare-receiver",
            "receiving-checkpoint",
            "controller-return",
            "capture-root-started",
            "capture-root-exited",
            "capture-cleanup-started",
            "capture-cleanup-complete",
            "capture-return",
            "evidence-copied",
        }
        if case == "antigravity-delivery":
            phases |= {"busy-from", "watcher", "timer", "primary-exit", "final-sync"}
        return phases
    if case in ("native-mcp-tmux", "mcp-owned-windows"):
        return {"entry", "controller-wait", "controller-return", "oracles", "workspace-teardown"}
    if case == "shared-cycle":
        return {
            "pytest",
            "entry",
            "controller-wait",
            "controller-return",
            "oracles",
            "workspace-teardown",
            "setup",
            "source-seed",
            "phase-start",
            "registration-wait",
            "registered",
            "input",
            "completion-wait",
            "checkpointed",
            "normal-close",
            "closed",
            "cleanup-view",
            "cleanup-export",
            "provider-shutdown",
            "provider-close",
            "provider-join",
            "provider-closed",
        }
    if case == "claude":
        return {"pytest", "entry", "collected"}
    if case in ("claude-ordinary", "claude-channels", "claude-imported"):
        return {"setup", "call", "teardown"}
    if case == "codex":
        return {"pytest", "entry", "collected"}
    if case in ("codex-managed", "codex-ordinary"):
        from tests.support.codex_progress import STAGES

        return {"setup", "call", "teardown"} | {
            scope + "-" + stage for scope, stages in STAGES.items() for stage in stages
        }
    return set()


def closed_antigravity_details(controller, case):
    """Same existing AG private state, closed independently of capture cleanup."""
    if (
        type(controller) is not dict
        or type(case) is not str
        or case
        not in {
            "antigravity-checkpoint",
            "antigravity-delivery",
        }
    ):
        return {}
    facts = {}
    if controller.get("result") in ("passed", "failed"):
        facts["result"] = controller["result"]
    if type(pid := controller.get("root_pid")) is int and 0 < pid < 2**31:
        facts["root_pid"] = pid
    if type(code := controller.get("root_exit")) is int and -255 <= code <= 255:
        facts["root_exit"] = code
    semantic = {
        phase
        for phase in progress_phases(case)
        if not phase.startswith("capture-")
        and phase not in {"controller-return", "evidence-copied"}
    } | {"complete"}
    if type(stage := controller.get("stage")) is str and stage in semantic:
        facts["stage"] = stage
        if type(controller.get("error_type")) is str and controller["error_type"] in {
            "AssertionError",
            "RuntimeError",
            "TimeoutError",
            "OSError",
            "ValueError",
            "KeyError",
            "TypeError",
            "GitHarnessError",
            "HistoryConflict",
            "AccessDenied",
            "NoSuchProcess",
            "ZombieProcess",
        }:
            facts.update(closed_cycle_primary(controller))
    return facts


def write_incomplete_report(
    path, case, phase, *, controller=None, counts=None, client=None, suite=None, manifest=None
):
    """Last observed stage only; this is never a test result or a cause."""
    phases = {
        "outer-runner": {"entry", "before-confinement", "before-capture"},
        "inner-runner": {"entry", "before-isolation", "before-pytest"},
        "antigravity": {"pytest"},
        "opencode": {"pytest"},
        "opencode-family": {
            "configure",
            "backend-start",
            "registration",
            "readiness",
            "timer",
            "route",
            "message",
            "reply",
            "exit",
            "cleanup",
            "controller-return",
        },
    }
    opencode_phases = {
        "entry",
        "controller-wait",
        "controller-return",
        "oracles",
        "provider-teardown",
        "provider-closed",
        "workspace-teardown",
        "configure",
        "startup",
        "readiness",
        "message",
        "reply",
        "retirement",
        "history-read",
        "import",
        "resume",
        "cleanup-io",
        "cleanup-server",
        "cleanup",
    }
    for case_name in ("family", "cases", "send", "cold"):
        phases.setdefault("opencode-" + case_name, set()).update(opencode_phases)
    if selected := progress_phases(case):
        phases[case] = selected
    if path is None:
        return
    if (
        type(case) is not str
        or case not in phases
        or type(phase) is not str
        or phase not in phases[case]
    ):
        return
    value = {"result": "incomplete", "case": case, "phase": phase}
    if (case in ("codex", "codex-managed", "codex-ordinary") or client == "codex") and (
        pin := codex_manifest_pin(manifest)
    ):
        value["pin"] = pin
    if case in ("outer-runner", "inner-runner"):
        if (
            type(client) is not str
            or client not in {"codex", "claude", "opencode", "pi", "antigravity"}
            or type(suite) is not str
            or suite not in {"foundation", "adapter", "acceptance", "cycle"}
        ):
            return
        value.update(client=client, suite=suite)
    if (
        case in {"antigravity-checkpoint", "antigravity-delivery"}
        and (
            phase == "controller-return"
            or phase.startswith("capture-")
            or phase == "evidence-copied"
        )
        and type(controller) is dict
    ):
        facts = closed_antigravity_details(controller, case)
        if facts:
            value["controller"] = facts
    if case == "opencode-family" and phase == "controller-return" and controller is not None:
        facts = controller if type(controller) is dict else {}
        value["controller"] = {
            "result": facts.get("result") if facts.get("result") in ("passed", "failed") else None,
            **{
                key: facts.get(key) if type(facts.get(key)) is bool else None
                for key in ("forced_tui", "forced_server")
            },
            **{
                key: facts.get(key)
                if type(facts.get(key)) is int and -255 <= facts[key] <= 255
                else None
                for key in ("tui_exit", "server_exit")
            },
        }
    if case in ("codex-managed", "codex-ordinary"):
        from tests.support.codex_progress import closed_controller_details

        if controller is None and phase in {
            "teardown",
            "capsule-oracles",
            "capsule-provider_teardown",
            "capsule-final_exports",
            "capsule-proxy_teardown",
        }:
            with suppress(OSError, ValueError, TypeError):
                prior = json.loads(Path(path).read_text())
                if (
                    type(prior) is dict
                    and prior.get("result") == "incomplete"
                    and prior.get("case") == case
                    and type(prior.get("phase")) is str
                    and prior["phase"] in progress_phases(case)
                ):
                    controller = prior.get("controller")
        if details := closed_controller_details(controller):
            value["controller"] = details
    if case in {"claude-channels", "claude-imported"}:
        from tests.native.claude.failure_projection import closed_channel_wait

        if controller is None and phase == "teardown":
            with suppress(OSError, ValueError, TypeError):
                prior = json.loads(Path(path).read_text())
                if (
                    type(prior) is dict
                    and prior.get("result") == "incomplete"
                    and prior.get("case") == case
                    and type(prior.get("phase")) is str
                    and prior["phase"] in progress_phases(case)
                    and prior.get("client", "claude") == "claude"
                    and prior.get("suite", "acceptance") in {"adapter", "acceptance"}
                ):
                    controller = prior.get("controller")
        if details := closed_channel_wait(controller):
            value["controller"] = details
    if case in {"native-mcp-tmux", "mcp-owned-windows"}:
        if controller is None and phase == "workspace-teardown":
            with suppress(OSError, ValueError, TypeError):
                if Path(path).stat().st_size <= FAILURE_REPORT_LIMIT:
                    prior = json.loads(Path(path).read_text())
                    if (
                        type(prior) is dict
                        and prior.get("result") == "incomplete"
                        and prior.get("case") == case
                        and prior.get("phase") in progress_phases(case)
                        and prior.get("client", "codex") == "codex"
                        and prior.get("suite", "cycle") == "cycle"
                    ):
                        controller = prior.get("controller")
        if details := closed_cycle_primary(controller):
            value["controller"] = details
    if type(counts) is dict:
        limits = {
            "phase_index": 5,
            "completed_phases": 6,
            "main_requests": 5,
            "auxiliary_requests": 6,
            "provider_rejections": 9,
        }
        selected = {
            key: number
            for key, maximum in limits.items()
            if type(number := counts.get(key)) is int and 0 <= number <= maximum
        }
        if selected:
            value["counts"] = selected
    with suppress(OSError, ValueError, TypeError):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        # One writer at a time; cancellation can leave the preceding complete JSON.
        temporary = path.with_name(path.name + ".incomplete.tmp")
        temporary.write_text(json.dumps(value) + "\n")
        temporary.replace(path)


def emit_claude_failure_facts(facts):
    """Optional duplicate of closed existing facts, never a private report dump."""
    with suppress(Exception):
        if type(facts) is not list or len(facts) > 11:
            return
        cases = {"claude-ordinary", "claude-imported", "claude-channels"}
        kinds = {
            "AssertionError",
            "RuntimeError",
            "TimeoutError",
            "TimeoutExpired",
            "OSError",
            "ValueError",
            "KeyError",
            "TypeError",
            "FileNotFoundError",
            "PermissionError",
            "ConnectionError",
            "GitHarnessError",
            "OwnedUnknown",
            "MetadataUnknown",
            "NoSuchProcess",
            "AccessDenied",
            "unknown",
        }
        files = {
            "controller.py",
            "channel_controller.py",
            "capsule.py",
            "channel_capsule.py",
            "import_capsule.py",
            "test_claude.py",
            "native_isolation.py",
            "run_native.py",
        }
        selected = {}
        for fact in facts:
            if type(fact) is not dict or fact.get("case") not in cases:
                continue
            value = {"case": fact["case"]}
            value["error_type"] = (
                fact.get("error_type") if fact.get("error_type") in kinds else "unknown"
            )
            if fact.get("error_file") in files:
                value["error_file"] = fact["error_file"]
            for key in ("error_line", "controller_exit", "audited_exit"):
                number = fact.get(key)
                low, high = (1, 1_000_000) if key == "error_line" else (-255, 255)
                if number is None or type(number) is int and low <= number <= high:
                    value[key] = number
            frames = fact.get("frames")
            if type(frames) is list and len(frames) <= 4:
                value["frames"] = [
                    {"file": frame["file"], "line": frame["line"]}
                    for frame in frames
                    if type(frame) is dict
                    and frame.get("file") in files
                    and type(frame.get("line")) is int
                    and 1 <= frame["line"] <= 1_000_000
                ]
            observation = fact.get("observation")
            if type(observation) is dict:
                closed = {}
                for key, maximum in (
                    ("selection_error_at_call", 4),
                    ("selection_reject_predicate", 7),
                    ("selection_error_group", 4),
                    ("wait_call_line", 1_000_000),
                    ("timeout_command_kind", 3),
                    ("timeout_operation", 11),
                    ("timeout_limit_ms", 1_000_000),
                    ("timeout_caller_file", 4),
                    ("timeout_caller_line", 1_000_000),
                    ("channel_failure_phase", 6),
                    ("channel_failure_type", 8),
                    ("channel_failure_site", 10),
                    ("channel_failure_last_callback", 2),
                    ("channel_failure_last_type", 8),
                    ("channel_failure_last_file", 12),
                    ("channel_failure_last_line", 1_000_000),
                    ("channel_failure_code", 4),
                    ("channel_failure_file", 12),
                    ("channel_failure_line", 1_000_000),
                    ("cli_command_kind", 2),
                    ("cli_operation", 11),
                    ("cli_expected_exit", 255),
                    ("cli_actual_exit", 255),
                    ("original_timer_exit_status", 255),
                    ("mcp_option_one_count", 40),
                    ("mcp_option_two_count", 40),
                    ("mcp_option_three_count", 40),
                    ("owned_pending_stage", 4),
                    ("owned_pending_error_group", 6),
                    ("owned_registration_error_group", 4),
                    ("composer_prompt_form", 4),
                    ("composer_lower_form", 3),
                    ("composer_prompt_length", 120),
                    ("composer_lower_length", 120),
                    ("native_metadata_error_group", 2),
                    ("native_metadata_status", 2),
                    *HTTP_FACTS.items(),
                ):
                    number = observation.get(key)
                    if key in observation and (
                        number is None
                        or type(number) is int
                        and (
                            -255
                            if key
                            in {
                                "cli_expected_exit",
                                "cli_actual_exit",
                                "original_timer_exit_status",
                            }
                            else 0
                            if key in HTTP_FACTS
                            or key
                            in {
                                "composer_prompt_length",
                                "composer_lower_length",
                                "mcp_option_one_count",
                                "mcp_option_two_count",
                                "mcp_option_three_count",
                            }
                            else 1
                        )
                        <= number
                        <= maximum
                    ):
                        closed[key] = number
                for key in (
                    "selection_missing_file_cause",
                    "selection_observed",
                    "owned_startup_pending",
                    "owned_registration_missing_cause",
                    "owned_owner_present",
                    "owned_owner_alive",
                    "owned_pending_missing_cause",
                    "owned_pending_validated",
                    "frame_theme_visible",
                    "frame_key_visible",
                    "frame_security_visible",
                    "frame_trust_visible",
                    "frame_mcp_visible",
                    "frame_dev_visible",
                    "frame_owned_warning",
                    "frame_channel_warning",
                    "frame_transport_warning",
                    "native_metadata_pid_known",
                    "native_metadata_sid_known",
                    "native_metadata_read",
                    "native_metadata_present",
                    "native_metadata_regular",
                    "native_metadata_size_ok",
                    "native_metadata_object",
                    "native_metadata_types_ok",
                    "native_metadata_missing_cause",
                    "native_metadata_pid_match",
                    "native_metadata_sid_match",
                    "native_metadata_cwd_match",
                    "native_metadata_version_match",
                    "native_metadata_kind_match",
                    "native_metadata_entrypoint_match",
                    "native_metadata_domain_match",
                    "native_metadata_start_grammar",
                ):
                    flag = observation.get(key)
                    if key in observation and (flag is None or type(flag) is bool):
                        closed[key] = flag
                closed.update(closed_text_facts(observation))
                value["observation"] = closed
            name = value["case"]
            if name in selected and selected[name] != value:
                return  # Conflicting duplicates are unavailable, not a chosen case.
            selected[name] = value
        if not selected:
            return
        line = (
            "\n"
            + json.dumps({"native_failure_facts": list(selected.values())}, separators=(",", ":"))
            + "\n"
        ).encode()
        if len(line) > FAILURE_REPORT_LIMIT:
            return
        # Direct descriptor output adds no Python buffer that a later
        # interpreter flush could turn into a different failure exit.
        if os.write(sys.stdout.fileno(), line) != len(line):
            raise OSError("optional failure-fact output was incomplete")


class NativeInterrupted(BaseException):
    """External runner cancellation, distinct from isolation or functional failure."""

    def __init__(self, signum):
        self.signum = signum
        super().__init__(f"signal={signum}")


def interrupted(signum, _frame):
    raise NativeInterrupted(signum)


def bounded_case(args):
    """One whole invocation, including normal owned cleanup; never a phase deadline."""
    arguments = [sys.executable, str(Path(__file__).resolve()), "--suite", args.suite]
    for flag in ("inside", "isolation_only", "linux_sudo", "task059_comparison"):
        if getattr(args, flag):
            arguments.append("--" + flag.replace("_", "-"))
    for flag in ("manifest", "client", "report"):
        if (value := getattr(args, flag)) is not None:
            arguments += ["--" + flag, str(value)]
    owned = Processes(SimpleNamespace(work=ROOT, environment=dict(os.environ)))
    identities = []
    cleanup = {"snapshot_complete": True, "group_complete": False}

    def progress(stage, pid, returncode):
        if stage == "cleanup-started" and returncode is None:
            try:
                # Rooted only in this owned child, before it can be terminated.
                for child in psutil.Process(pid).children(recursive=True):
                    with suppress(psutil.NoSuchProcess):
                        identities.append((child.pid, child.create_time()))
            except psutil.Error:
                cleanup["snapshot_complete"] = False
        elif stage == "cleanup-complete":
            cleanup["group_complete"] = True

    previous = {s: signal.signal(s, interrupted) for s in (signal.SIGTERM, signal.SIGINT)}
    try:
        try:
            result = owned.capture(arguments, timeout=args.case_timeout, progress=progress)
        except (subprocess.TimeoutExpired, NativeInterrupted, OSError, ValueError) as error:
            if not cleanup["group_complete"]:
                for process in owned.children:
                    if process.poll() is None:
                        progress("cleanup-started", process.pid, None)
                try:
                    owned.close()
                    cleanup["group_complete"] = True
                except Exception:
                    pass  # Retain the original interruption and truthful cleanup state.
            remaining = []
            for pid, birth in identities:
                try:
                    child = psutil.Process(pid)
                    if child.create_time() == birth and child.is_running():
                        child.terminate()
                        remaining.append(child)
                except psutil.NoSuchProcess:
                    pass
                except psutil.Error:
                    cleanup["snapshot_complete"] = False
            _, alive = psutil.wait_procs(remaining, timeout=5)
            for child in alive:
                try:
                    if child.is_running():
                        child.kill()  # psutil retains/rechecks the captured birth identity.
                except psutil.NoSuchProcess:
                    pass
                except psutil.Error:
                    cleanup["snapshot_complete"] = False
            _, alive = psutil.wait_procs(alive, timeout=3)
            code = (
                124
                if isinstance(error, subprocess.TimeoutExpired)
                else 128 + error.signum
                if isinstance(error, NativeInterrupted)
                else 4
            )
            facts = {
                "exit": code,
                "error_type": type(error).__name__,
                "captured_cleanup_complete": all(cleanup.values()) and not alive,
            }
            if isinstance(error, subprocess.TimeoutExpired):
                facts["timeout_seconds"] = error.timeout
            for name, stream in (("output", sys.stdout), ("stderr", sys.stderr)):
                value = getattr(error, name, None)
                if value:
                    stream.write(
                        value.decode(errors="replace") if isinstance(value, bytes) else value
                    )
            if args.report:
                from git_harness.session import atomic_json

                report = {"result": "incomplete", "client": args.client, "suite": args.suite}
                prior_outcome = "read-error"
                completed_prior = False
                try:
                    if args.report.stat().st_size <= COMPLETED_REPORT_LIMIT:
                        with args.report.open("rb") as stream:
                            raw = stream.read(COMPLETED_REPORT_LIMIT + 1)
                        if len(raw) > COMPLETED_REPORT_LIMIT:
                            prior_outcome = "overbound"
                        else:
                            prior = json.loads(raw)
                            if type(prior) is not dict:
                                prior_outcome = "JSON-invalid"
                            elif (
                                prior.get("client", args.client) != args.client
                                or prior.get("suite", args.suite) != args.suite
                            ):
                                prior_outcome = "scope-rejected"
                            elif "tests" in prior:
                                completed_report_bytes(prior, args.client, args.suite)
                                report, completed_prior = prior, True
                                prior_outcome = "accepted"
                            elif len(raw) <= FAILURE_REPORT_LIMIT:
                                report = prior
                                prior_outcome = "accepted"
                            else:
                                prior_outcome = "overbound"
                    else:
                        prior_outcome = "overbound"
                except FileNotFoundError:
                    prior_outcome = "absent"
                except (ValueError, UnicodeError, TypeError, RecursionError):
                    prior_outcome = "JSON-invalid"
                except OSError:
                    pass
                with suppress(Exception):
                    print("native_watchdog_prior: " + prior_outcome, file=sys.stderr, flush=True)
                report["case_watchdog"] = facts
                try:
                    args.report.parent.mkdir(parents=True, exist_ok=True)
                    if completed_prior:
                        write_completed_report(args.report, report, args.client, args.suite)
                    else:
                        atomic_json(args.report, report)
                    # This sanitized report crosses the container/runner UID boundary.
                    args.report.chmod(0o644)
                except Exception:
                    print("native_runner_report_unavailable", file=sys.stderr)
            print("native_case_failed: " + json.dumps(facts), file=sys.stderr, flush=True)
            return code
        sys.stdout.write(result.stdout.decode(errors="replace"))
        sys.stderr.write(result.stderr.decode(errors="replace"))
        return result.returncode
    finally:
        if not cleanup["group_complete"]:
            with suppress(Exception):
                owned.close()
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--isolation-only", action="store_true")
    parser.add_argument("--task059-comparison", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument(
        "--linux-sudo",
        action="store_true",
        help="use privileged namespaces on clean hosted Linux runners",
    )
    parser.add_argument(
        "--suite", choices=("foundation", "adapter", "acceptance", "cycle"), default="foundation"
    )
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--client", choices=("codex", "claude", "opencode", "pi", "antigravity"))
    parser.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument(
        "--case-timeout", type=float, help="whole-invocation CI watchdog in seconds"
    )
    parser.add_argument(
        "--report", type=Path, help="write native counts and bounded fixture evidence"
    )
    args = parser.parse_args(argv)
    if args.task059_comparison and (sys.platform != "linux" or not Path("/.dockerenv").is_file()):
        parser.error("TASK059 native comparison requires existing isolated Linux Docker")
    if args.task059_comparison and (
        args.suite != "acceptance" or args.client not in {"codex", "claude"}
    ):
        parser.error("TASK059 comparison requires --suite acceptance and codex or claude")
    if Path.cwd() != ROOT:
        parser.error("run product commands from works/")
    if not args.isolation_only and (args.manifest is None or args.client is None):
        parser.error("native client gates require a provisioned --manifest and --client")
    if args.case_timeout is not None:
        if not math.isfinite(args.case_timeout) or args.case_timeout <= 0:
            parser.error("case timeout must be finite and positive")
        return bounded_case(args)
    progress = []
    previous_signals = {}
    runner_phase = None

    def runner_progress(phase):
        nonlocal runner_phase
        if sys.platform == "darwin" and not args.isolation_only and args.report and args.client:
            runner_phase = phase
            write_incomplete_report(
                args.report,
                "inner-runner" if args.inside else "outer-runner",
                phase,
                client=args.client,
                suite=args.suite,
                manifest=args.manifest,
            )

    try:
        if (
            args.report
            and not args.isolation_only
            and (
                args.inside
                and args.suite in {"acceptance", "cycle"}
                or sys.platform == "darwin"
                and not args.inside
                and args.client == "codex"
                and args.suite in {"acceptance", "adapter"}
            )
        ):
            for signum in (signal.SIGINT, signal.SIGTERM):
                previous_signals[signum] = signal.signal(signum, interrupted)
        runner_progress("entry")
        if args.inside:
            enable_loopback()
            runner_progress("before-isolation")
            evidence = verify_isolation()
            print(json.dumps(evidence), flush=True)
            if args.isolation_only:
                if args.report:
                    args.report.parent.mkdir(parents=True, exist_ok=True)
                    args.report.write_text(
                        json.dumps(
                            {
                                **evidence,
                                "platform": sys.platform,
                                "architecture": platform.machine(),
                                "os_release": platform.release(),
                            },
                            indent=2,
                        )
                        + "\n"
                    )
                return 0
            if sys.platform not in {"linux", "darwin"}:
                raise IsolationUnavailable(
                    "native client confinement is unavailable; no client launched"
                )
            import pytest

            from tests.support.acceptance import CLIENTS, acceptance_nodes, integration_nodes

            nodes = (
                acceptance_nodes(args.client)
                if args.suite in {"adapter", "acceptance"}
                else integration_nodes()[1:]
                if args.suite == "cycle"
                else [str(ROOT / "tests/native/test_pinned_version.py")]
            )
            if args.task059_comparison:
                os.environ["GIT_HARNESS_TASK059_COMPARISON"] = "1"
                nodes = [
                    str(ROOT / "tests/native/test_startup_comparison.py")
                    + "::test_"
                    + args.client
                    + "_startup_comparison"
                ]

            junit = Path(tempfile.gettempdir()) / "native-junit.xml"
            progress_report = (
                args.report.resolve()
                if args.report
                and (
                    args.suite == "cycle"
                    or args.client in {"codex", "claude", "opencode"}
                    and args.suite in {"adapter", "acceptance"}
                    or args.client == "antigravity"
                    and args.suite in {"adapter", "acceptance"}
                )
                else None
            )
            if args.client != "codex" or args.suite == "cycle":
                write_incomplete_report(
                    progress_report,
                    "shared-cycle" if args.suite == "cycle" else args.client,
                    "pytest",
                )
            # Safe provenance is printed before any Native case can block.
            with suppress(OSError, ValueError, KeyError, TypeError):
                manifest = json.loads(args.manifest.read_text())
                print(
                    json.dumps(
                        {
                            "native_case_start": {
                                "client": args.client,
                                "suite": args.suite,
                                "platform": sys.platform,
                                "architecture": platform.machine(),
                                "clients": {
                                    name: {
                                        key: record[key]
                                        for key in CLIENT_REPORT_FIELDS
                                        if key in record and key not in {"source", "package"}
                                    }
                                    for name, record in manifest["clients"].items()
                                    if args.suite == "cycle" or name == args.client
                                },
                                "node": {
                                    key: manifest["node"][key]
                                    for key in ("version", "sha256", "archive_sha256")
                                },
                            }
                        }
                    ),
                    flush=True,
                )
            with tempfile.TemporaryDirectory(prefix="native-tests-") as directory:
                if progress_report is None or args.client == "codex" and args.suite != "cycle":
                    runner_progress("before-pytest")
                result, completed = None, False
                try:
                    result = pytest.main(
                        [
                            "-o",
                            "addopts=",
                            "-m",
                            "native",
                            "--strict-markers",
                            "-q",
                            "--junitxml",
                            str(junit),
                            "--basetemp",
                            directory,
                            "--native-manifest",
                            str(args.manifest.resolve()),
                            "--native-client",
                            args.client,
                            *(
                                ["--native-progress-report", str(progress_report)]
                                if progress_report
                                else []
                            ),
                            *nodes,
                        ]
                    )
                    if args.report:
                        from scripts.report_ci import summarize

                        report = summarize(junit)
                        paths = sorted(
                            {
                                path.resolve()
                                for path in Path(directory).glob("*/native-failure.json")
                            }
                        )
                        if len(paths) > REPORT_ITEMS or any(
                            path.stat().st_size > FAILURE_REPORT_LIMIT for path in paths
                        ):
                            raise ValueError(
                                "native failure summaries exceed the finite case bounds"
                            )
                        report["failure_facts"] = [json.loads(path.read_text()) for path in paths]
                        observations = sorted(
                            {
                                path.resolve()
                                for path in Path(directory).glob("*/native-observation.json")
                            }
                        )
                        if len(observations) > REPORT_ITEMS or any(
                            path.stat().st_size > OBSERVATION_REPORT_LIMIT for path in observations
                        ):
                            raise ValueError(
                                "native observation summaries exceed finite case bounds"
                            )
                        report["observations"] = [
                            json.loads(path.read_text()) for path in observations
                        ]
                        report.update(
                            client=args.client,
                            suite=args.suite,
                            exit=int(result),
                            platform=sys.platform,
                            architecture=platform.machine(),
                            os_release=platform.release(),
                        )
                        manifest = json.loads(args.manifest.read_text())
                        pin = manifest["clients"][args.client]
                        report["pin"] = {
                            key: pin[key] for key in CLIENT_REPORT_FIELDS if key in pin
                        }
                        if args.suite == "cycle":
                            report["diagnostics"] = cycle_diagnostics(directory)
                            report["clients"] = {
                                name: {
                                    key: record[key]
                                    for key in CLIENT_REPORT_FIELDS
                                    if key in record
                                }
                                for name, record in manifest["clients"].items()
                            }
                        report["node"] = {
                            key: manifest["node"][key]
                            for key in ("version", "sha256", "archive_sha256")
                        }
                        write_completed_report(args.report, report, args.client, args.suite)
                        if (
                            sys.platform == "darwin"
                            and args.client == "claude"
                            and args.suite in {"acceptance", "adapter"}
                            and result != 0
                        ):
                            emit_claude_failure_facts(report["failure_facts"])
                    completed = True
                    return result
                finally:
                    if (
                        args.report
                        and (not completed or result != 0)
                        and args.client in CLIENTS
                        and args.suite in {"acceptance", "cycle"}
                    ):
                        # Preserve the existing private bytes before basetemp
                        # cleanup even when pytest was interrupted. One copy;
                        # observer failure must not replace the primary result.
                        try:
                            retain_private_evidence(directory, args.report.with_suffix(".private"))
                        except Exception as error:
                            print(
                                "native evidence retention incomplete: " + type(error).__name__,
                                file=sys.stderr,
                            )

        tools = {
            name: path
            for name in ("sandbox-exec", "unshare", "sudo")
            if (path := shutil.which(name))
        }
        arguments = [sys.executable, str(Path(__file__).resolve()), "--inside"]
        arguments += ["--suite", args.suite]
        if args.task059_comparison:
            arguments.append("--task059-comparison")
        if args.report:
            arguments += ["--report", str(args.report.resolve())]
        arguments += (
            ["--isolation-only"]
            if args.isolation_only
            else ["--manifest", str(args.manifest.resolve()), "--client", args.client]
        )
        runner_progress("before-confinement")
        confined = confinement_command(sys.platform, arguments, tools, linux_sudo=args.linux_sudo)
        with tempfile.TemporaryDirectory(prefix="as-native-", dir="/tmp") as temporary:
            workspace = Workspace(Path(temporary))
            # Test dependencies are already installed by locked uv sync. Disable
            # user plugin auto-discovery and all inherited provider variables.
            workspace.environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
            workspace.environment["PYTHONFAULTHANDLER"] = "1"
            workspace.work = ROOT
            owned = Processes(workspace)
            if sys.platform == "darwin":
                runner_progress("before-capture")
                try:
                    result = owned.capture(confined)
                except (
                    IsolationUnavailable,
                    OSError,
                    subprocess.TimeoutExpired,
                    ValueError,
                    NativeInterrupted,
                ):
                    if (
                        args.report
                        and not args.isolation_only
                        and args.client == "codex"
                        and args.suite in {"acceptance", "adapter"}
                    ):
                        with suppress(Exception):
                            from tests.support.codex_progress import recover

                            progress = recover(workspace.environment["TMPDIR"])
                    raise
                sys.stdout.write(result.stdout.decode(errors="replace"))
                sys.stderr.write(result.stderr.decode(errors="replace"))
                return result.returncode
            process = owned.spawn(confined)
            try:
                out, err = process.communicate()
                sys.stdout.write(out.decode(errors="replace"))
                sys.stderr.write(err.decode(errors="replace"))
                return process.returncode
            finally:
                owned.close()
    except (
        IsolationUnavailable,
        OSError,
        subprocess.TimeoutExpired,
        ValueError,
        NativeInterrupted,
    ) as exc:
        code = 128 + exc.signum if isinstance(exc, NativeInterrupted) else 4
        if args.report and sys.platform == "darwin":
            failure = {
                "client": args.client,
                "suite": args.suite,
                "exit": code,
                "platform": sys.platform,
                "architecture": platform.machine(),
                "error_scope": "inner_entrypoint" if args.inside else "outer_runner",
                "error_type": type(exc).__name__,
            }
            if runner_phase is not None:
                failure["phase"] = runner_phase
            if args.client == "codex" and (pin := codex_manifest_pin(args.manifest)):
                failure["pin"] = pin
            if isinstance(exc, NativeInterrupted):
                failure["interrupted_signal"] = exc.signum
            if progress:
                failure["progress"] = {"incomplete": True, "cases": progress}
            if isinstance(exc, subprocess.TimeoutExpired):
                failure["timeout_seconds"] = exc.timeout
            try:
                from git_harness.session import atomic_json

                with suppress(OSError, ValueError):
                    prior_text = args.report.read_text()
                    prior = json.loads(prior_text)
                    if (
                        type(prior) is dict
                        and prior.get("result") == "incomplete"
                        and prior.get("client", args.client) == args.client
                        and prior.get("suite", args.suite) == args.suite
                        and type(prior.get("case")) is str
                        and type(prior.get("phase")) is str
                        and (
                            (
                                not args.inside
                                and args.client in {"codex", "claude"}
                                and args.suite in {"adapter", "acceptance"}
                                and prior["case"].split("-", 1)[0] == args.client
                            )
                            or (
                                args.client == "claude"
                                and args.suite in {"adapter", "acceptance"}
                                and prior["case"] == "claude-imported"
                            )
                            or (
                                args.client == "codex"
                                and args.suite == "cycle"
                                and prior["case"]
                                in {"shared-cycle", "native-mcp-tmux", "mcp-owned-windows"}
                            )
                            or (
                                args.client == "antigravity"
                                and args.suite == "acceptance"
                                and prior["case"]
                                in {"antigravity-checkpoint", "antigravity-delivery"}
                                and len(prior_text.encode("utf-8")) <= FAILURE_REPORT_LIMIT
                            )
                        )
                        and prior["phase"] in progress_phases(prior["case"])
                    ):
                        failure["inner_progress"] = {
                            key: prior[key] for key in ("result", "case", "phase")
                        }
                        if prior["case"] in {"codex-managed", "codex-ordinary"}:
                            from tests.support.codex_progress import closed_controller_details

                            if details := closed_controller_details(prior.get("controller")):
                                failure["inner_progress"]["controller"] = details
                        elif prior["case"] in {"native-mcp-tmux", "mcp-owned-windows"}:
                            if details := closed_cycle_primary(prior.get("controller")):
                                failure["inner_progress"]["controller"] = details
                        elif args.client == "antigravity":
                            if details := closed_antigravity_details(
                                prior.get("controller"), prior["case"]
                            ):
                                failure["inner_progress"]["controller"] = details
                        elif prior["case"] in {"claude-channels", "claude-imported"}:
                            from tests.native.claude.failure_projection import closed_channel_wait

                            if details := closed_channel_wait(prior.get("controller")):
                                failure["inner_progress"]["controller"] = details
                    if (
                        type(prior) is dict
                        and prior.get("client") == args.client
                        and prior.get("suite") == args.suite
                    ):
                        if (
                            not args.inside
                            and prior.get("result") == "incomplete"
                            and prior.get("case") == "inner-runner"
                            and prior.get("phase") in ("entry", "before-isolation", "before-pytest")
                        ):
                            failure["inner_progress"] = {
                                key: prior[key]
                                for key in ("result", "case", "phase", "client", "suite")
                            }
                        elif (
                            type(prior.get("inner_progress")) is dict
                            and prior["inner_progress"].get("result") == "incomplete"
                            and (
                                (
                                    args.client == "claude"
                                    and args.suite in {"adapter", "acceptance"}
                                    and prior["inner_progress"].get("case") == "claude-imported"
                                )
                                or (
                                    args.client == "antigravity"
                                    and args.suite == "acceptance"
                                    and type(prior["inner_progress"].get("case")) is str
                                    and prior["inner_progress"].get("case")
                                    in {"antigravity-checkpoint", "antigravity-delivery"}
                                    and len(prior_text.encode("utf-8")) <= FAILURE_REPORT_LIMIT
                                )
                            )
                            and type(prior["inner_progress"].get("phase")) is str
                            and prior["inner_progress"]["phase"]
                            in progress_phases(prior["inner_progress"]["case"])
                            and prior["inner_progress"].get("client", args.client) == args.client
                            and prior["inner_progress"].get("suite", args.suite) == args.suite
                        ):
                            from tests.native.claude.failure_projection import closed_channel_wait

                            observed = prior["inner_progress"]
                            failure["inner_progress"] = {
                                key: observed[key] for key in ("result", "case", "phase")
                            }
                            details = (
                                closed_antigravity_details(
                                    observed.get("controller"), observed["case"]
                                )
                                if args.client == "antigravity"
                                else closed_channel_wait(observed.get("controller"))
                            )
                            if details:
                                failure["inner_progress"]["controller"] = details
                        elif (
                            not args.inside
                            and set(prior)
                            >= {
                                "client",
                                "suite",
                                "exit",
                                "platform",
                                "architecture",
                                "phase",
                                "error_scope",
                                "error_type",
                                "interrupted_signal",
                            }
                            and not set(prior)
                            - {
                                "client",
                                "suite",
                                "exit",
                                "platform",
                                "architecture",
                                "phase",
                                "error_scope",
                                "error_type",
                                "interrupted_signal",
                                "pin",
                                "progress",
                            }
                            and len(prior_text.encode("utf-8")) <= FAILURE_REPORT_LIMIT
                            and prior.get("error_scope") == "inner_entrypoint"
                            and prior.get("error_type") == "NativeInterrupted"
                            and prior.get("platform") == sys.platform
                            and type(prior.get("architecture")) is str
                            and 0 < len(prior["architecture"]) <= 80
                            and prior.get("phase") in ("entry", "before-isolation", "before-pytest")
                            and type(prior.get("interrupted_signal")) is int
                            and prior["interrupted_signal"] in (signal.SIGINT, signal.SIGTERM)
                            and type(prior.get("exit")) is int
                            and prior["exit"] == 128 + prior["interrupted_signal"]
                            and all(
                                type(prior[key]) is dict
                                for key in ("pin", "progress")
                                if key in prior
                            )
                        ):
                            # A closed inner interruption is not a completed pytest result.
                            failure["inner_progress"] = {
                                "result": "incomplete",
                                "case": "inner-runner",
                                "phase": prior["phase"],
                                "client": args.client,
                                "suite": args.suite,
                                "controller": {
                                    key: prior[key]
                                    for key in (
                                        "error_type",
                                        "error_scope",
                                        "exit",
                                        "interrupted_signal",
                                    )
                                },
                            }
                        elif (
                            isinstance(exc, NativeInterrupted)
                            and type(prior.get("tests")) is int
                            and type(prior.get("exit")) is int
                        ):
                            # Preserve a completed inner result if cancellation follows it.
                            prior["outer_interruption"] = failure
                            failure = prior
                args.report.parent.mkdir(parents=True, exist_ok=True)
                if "tests" in failure:
                    write_completed_report(args.report, failure, args.client, args.suite)
                else:
                    atomic_json(args.report, failure)
            except (OSError, ValueError):
                print("native_runner_report_unavailable", file=sys.stderr)
        label = (
            "native_interrupted"
            if isinstance(exc, NativeInterrupted)
            else "native_isolation_unavailable"
        )
        print(f"{label}: {exc}", file=sys.stderr)
        return code
    finally:
        for signum, previous in previous_signals.items():
            signal.signal(signum, previous)


if __name__ == "__main__":
    raise SystemExit(main())
