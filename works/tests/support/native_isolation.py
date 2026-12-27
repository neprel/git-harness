"""Fail-closed native test confinement. Never used by the runtime package."""

import errno
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

FAILURE_REPORT_LIMIT = 16 * 1024


class IsolationUnavailable(RuntimeError):
    pass


def junit_failure_locations(path: Path) -> list[dict]:
    """Source locations only when a capsule failed before saving its report."""
    from xml.etree import ElementTree

    assert path.stat().st_size <= 16 * 1024**2
    result = []
    for failure in ElementTree.parse(path).getroot().iter():
        if failure.tag not in {"failure", "error"}:
            continue
        locations = re.findall(
            r"([A-Za-z_0-9./-]+\.py):(\d+): ([A-Za-z_][A-Za-z_0-9]{0,63})",
            failure.text or "",
        )[-4:]
        result.append(
            {
                "error_type": locations[-1][2] if locations else "unknown",
                "frames": [
                    {"file": Path(name).name[:80], "line": int(line)} for name, line, _ in locations
                ],
            }
        )
    assert len(result) <= 11 and len(json.dumps(result).encode()) <= 2048
    return result


def closed_codex_hook_error(value, *, secrets=(), paths=()):
    """One bounded fixture SYSTEM block; no terminal/conversation fallback."""
    if type(value) is not str:
        return None
    contexts = ("runtime", "browser", "unlocated")
    if value in {
        f"Unattributed hook marker ({context}); no Native feedback header captured."
        for context in contexts
    }:
        return value
    lines = value.splitlines()
    if (
        len(lines) < 2
        or lines[0] not in {f"Native hook feedback ({context}):" for context in contexts}
        or lines[1] != "• Hook failed"
        or any(
            not re.match(r"^(?:[ \t]*[└│]|[ \t]{4,}\S|\[truncated\]$)", line) for line in lines[2:]
        )
    ):
        return None
    return _closed_codex_diagnostic_text(value, secrets=secrets, paths=paths)


def _closed_codex_diagnostic_text(value, *, secrets=(), paths=()):
    """Shared bounded redaction; callers define which diagnostic source is allowed."""
    # Decode complete embedded containers to retain the explanation after them.
    # An incomplete container has no safe end: omit the rest of the block.
    container = re.compile(r'\{|\[(?=\s*(?:["{\[\]\d-]|true\b|false\b|null\b|$))')
    offset = 0
    while match := container.search(value, offset):
        try:
            _, size = json.JSONDecoder().raw_decode(value[match.start() :])
            end = match.start() + size
        except ValueError:
            end = len(value)
        value = value[: match.start()] + "[hook data omitted]" + value[end:]
        offset = match.start() + len("[hook data omitted]")
    credential_value = (
        r"""(?:\[credential omitted\]|"(?:\\.|[^"\\])*(?:"|$)|'(?:\\.|[^'\\])*(?:'|$)|[^\s,;]+)"""
    )
    value = re.sub(
        r"(?is)\b(?:bearer|basic)\s+" + credential_value, "[authorization omitted]", value
    )
    value = re.sub(
        r"(?is)\b((?:api[_-]?key|token|secret|password|credential)\s*[:=]\s*)" + credential_value,
        r"\1[credential omitted]",
        value,
    )
    value = re.sub(r"\bsk-[A-Za-z0-9_-]+", "[credential omitted]", value)
    value = re.sub(r"(https?://)[^/\s@]+@", r"\1[credentials omitted]@", value)
    value = re.sub(r"/(?:Users|home|private|tmp|workspace)/[^\s:'\"<>]+", "[path omitted]", value)
    for secret in sorted((s for s in secrets if type(s) is str and s), key=len, reverse=True):
        value = value.replace(secret, "[fixture credential]")
    for path in sorted((p for p in paths if type(p) is str and p), key=len, reverse=True):
        value = value.replace(path, "[fixture path]")
    value = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", "[control omitted]", value)
    lines = value.splitlines()
    truncated = len(lines) > 8 or len(value.encode()) > 2048
    value = "\n".join(lines[:7] if truncated else lines)
    if truncated:
        value = value.encode()[: 2048 - len("\n[truncated]")].decode(errors="ignore")
        value += "\n[truncated]"
    return value


def closed_codex_hook_commands(value):
    """Command-runner CLOSE facts only; completed does not mean exit zero."""
    if type(value) is not list or len(value) > 32:
        return None
    keys = {"event_name", "source", "display_order", "command_outcome"}
    outcomes = {"completed", "trust_error", "spawn_error", "stdin_error", "wait_error", "timeout"}
    rows = []
    for row in value:
        if (
            type(row) is not dict
            or set(row) != keys
            or type(row["event_name"]) is not str
            or row["event_name"] not in {"SessionStart", "SessionEnd"}
            or row["source"] != "user"
            or type(row["display_order"]) is not int
            or not 0 <= row["display_order"] <= 255
            or type(row["command_outcome"]) is not str
            or row["command_outcome"] not in outcomes
        ):
            return None
        rows.append(dict(row))
    return rows


def record_failure(output: Path, case: str, report: dict, stderr: bytes = b"") -> dict:
    """Persist bounded facts and validated Claude diagnostic text, never buffers."""
    if report.get("result") == "passed":
        return {}
    state = report.get("controller", {})
    if not isinstance(state, dict):
        state = {}
    error = state.get("error_type") or state.get("error") or report.get("error", "unknown")
    kind = re.match(r"[A-Za-z_][A-Za-z_0-9]{0,63}", str(error))
    trace = str(state.get("traceback") or report.get("traceback", ""))[-65536:]
    trace += stderr[-65536:].decode(errors="replace")
    frames = re.findall(r'File "([^"\n]+)", line (\d+), in ([\w<>]+)', trace)[-4:]
    facts = {
        "case": case,
        "error_type": kind.group() if kind else "unknown",
        "frames": [
            {"file": Path(path).name[:80], "line": int(line), "function": name[:80]}
            for path, line, name in frames
        ],
    }
    for key in ("stage", "error_line", "controller_exit", "audited_exit"):
        value = state.get(key, report.get(key))
        if (
            isinstance(value, (int, bool))
            or value is None
            or (key == "stage" and re.fullmatch(r"[A-Za-z_ -]{1,64}", str(value)))
        ):
            facts[key] = value
    source_file = state.get("error_file", report.get("error_file"))
    if isinstance(source_file, str) and re.fullmatch(
        r"[A-Za-z_][A-Za-z_0-9]{0,75}\.py", source_file
    ):
        facts["error_file"] = source_file
    worker = state.get("closing_worker", {})
    facts["closing_worker"] = {
        key: value
        for key, value in worker.items()
        if key in {"pid", "birth_matches", "alive"}
        and (isinstance(value, (int, bool)) or value is None)
    }
    if worker.get("status") in {"running", "sleeping", "zombie", "dead", "stopped"}:
        facts["closing_worker"]["status"] = worker["status"]
    observation = state.get("failure_observation", {})
    facts["observation"] = {
        key: value
        for key, value in observation.items()
        if re.fullmatch(r"[a-z_]{1,48}", key)
        and (isinstance(value, (int, bool)) or value is None)
        and (
            key not in {"original_timer_exit_status", "foreground_exit_status", "host_exit_status"}
            or value is None
            or type(value) is int
            and -255 <= value <= 255
        )
        and (
            key not in {"exit_requested", "exit_confirmed", "host_tool_observed"}
            or type(value) is bool
        )
    }
    if isinstance(observation.get("failed_command"), str) and observation["failed_command"] in {
        "config",
        "prime",
        "message",
        "sync",
        "stop",
        "watcher",
        "timer",
    }:
        facts["observation"]["failed_command"] = observation["failed_command"]
    if case in {"codex", "native-mcp-tmux"}:
        from tests.support.codex_progress import closed_retained_diagnostics

        retained = closed_retained_diagnostics(
            report.get(
                "retained_target_diagnostics_unattributed",
                state.get("retained_target_diagnostics_unattributed"),
            )
        )
        if retained:
            facts["retained_target_diagnostics_unattributed"] = retained
    if case == "codex":
        from tests.support.codex_progress import controller_details

        details = controller_details(state)
        if details:
            facts["controller_details"] = details
        hook_error = closed_codex_hook_error(state.get("hook_error"))
        if hook_error is not None:
            facts["hook_error"] = hook_error
        hook_commands = closed_codex_hook_commands(
            state.get("hook_commands", report.get("hook_commands"))
        )
        if hook_commands is not None:
            facts["hook_commands"] = hook_commands
    if case in {"claude-ordinary", "claude-imported", "claude-channels", "native-mcp-tmux"}:
        with suppress(Exception):
            from tests.native.claude.failure_projection import (
                closed_text_facts,
                later_message_snapshot,
            )

            projected = dict(observation)
            if case == "claude-ordinary":
                projected["resume_history"] = state.get("resume_history")
            if case in {"claude-ordinary", "claude-imported"}:
                with suppress(Exception):
                    projected["cli_later_snapshot"] = later_message_snapshot(state)
            facts["observation"].update(closed_text_facts(projected))
    if case in {"shared-cycle", "native-mcp-tmux"}:
        with suppress(Exception):
            from tests.native.cycle_observation import closed_cycle_details

            details = closed_cycle_details(state)
            if details:
                facts["cycle_details"] = details
    provider = state.get("provider", {})
    for key in ("main", "aux"):
        if isinstance(provider.get(key), int):
            facts["observation"]["provider_" + key + "_after_cleanup"] = provider[key]
    encoded = json.dumps(facts, separators=(",", ":"))
    if len(encoded.encode()) + 1 > FAILURE_REPORT_LIMIT and "cycle_details" in facts:
        frame = facts["cycle_details"].get("last_frame")
        if frame is not None:
            frame.update(rows=None, rows_status="oversize")
            encoded = json.dumps(facts, separators=(",", ":"))
    assert len(encoded.encode()) + 1 <= FAILURE_REPORT_LIMIT
    (output.parent / "native-failure.json").write_text(encoded + "\n")
    return facts


def confinement_command(
    platform: str, command: list[str], tools: dict[str, str], *, linux_sudo=False
) -> list[str]:
    if platform == "darwin" and tools.get("sandbox-exec"):
        profile = (
            "(version 1) (allow default) (deny network*) "
            '(allow network-outbound (remote ip "localhost:*")) '
            '(allow network-bind (local ip "localhost:*")) '
            '(allow network-inbound (local ip "localhost:*")) '
            "(allow network-bind (local unix-socket)) "
            "(allow network-outbound (remote unix-socket)) "
            "(allow network-inbound (local unix-socket))"
        )
        return [tools["sandbox-exec"], "-p", profile, *command]
    if platform == "linux" and tools.get("unshare"):
        if linux_sudo:
            if not tools.get("sudo"):
                raise IsolationUnavailable("non-interactive sudo is required for hosted namespaces")
            return [
                tools["sudo"],
                "--non-interactive",
                "--",
                tools["unshare"],
                "--net",
                "--pid",
                "--fork",
                "--kill-child",
                "--mount-proc",
                "--",
                *command,
            ]
        return [
            tools["unshare"],
            "--user",
            "--map-root-user",
            "--net",
            "--pid",
            "--fork",
            "--kill-child",
            "--mount-proc",
            "--",
            *command,
        ]
    raise IsolationUnavailable("no supported OS network confinement; native execution refused")


def enable_loopback() -> None:
    if sys.platform == "linux":
        import fcntl
        import struct

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as control:
            interface = struct.pack("16sH14x", b"lo", 0)
            state = fcntl.ioctl(control, 0x8913, interface)  # SIOCGIFFLAGS
            flags = struct.unpack("16sH14x", state)[1]
            if not flags & 1:
                fcntl.ioctl(control, 0x8914, struct.pack("16sH14x", b"lo", flags | 1))


def verify_isolation() -> dict:
    """Test actual child socket calls; a timeout is never accepted as denial."""
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(2)
        script = f"""
import errno,json,socket
socket.create_connection(('127.0.0.1',{listener.getsockname()[1]})).close()
results={{}}
for name,family,kind,address in [
 ('ipv4',socket.AF_INET,socket.SOCK_STREAM,('198.51.100.1',443)),
 ('ipv6',socket.AF_INET6,socket.SOCK_STREAM,('2001:db8::1',443)),
 ('dns',socket.AF_INET,socket.SOCK_DGRAM,('192.0.2.53',53))]:
 try:
  with socket.socket(family,kind) as client:
   client.settimeout(1)
   if kind==socket.SOCK_DGRAM: client.sendto(b'probe',address)
   else: client.connect(address)
 except OSError as exc: results[name]=exc.errno
 else: results[name]=0
print(json.dumps(results))
"""
        result = subprocess.run(
            [sys.executable, "-c", script],
            env=dict(os.environ),
            capture_output=True,
            text=True,
        )
    if result.returncode:
        raise IsolationUnavailable("loopback/child confinement check failed")
    try:
        outcomes = json.loads(result.stdout)
    except ValueError as exc:
        raise IsolationUnavailable("invalid confinement evidence") from exc
    denied = {errno.EPERM, errno.EACCES, errno.ENETUNREACH, errno.EAFNOSUPPORT}
    if set(outcomes) != {"ipv4", "ipv6", "dns"} or any(v not in denied for v in outcomes.values()):
        raise IsolationUnavailable("non-loopback egress was not demonstrably denied")
    return {"loopback": "connected", "child_denials": outcomes}


def run_audited_client(
    argv: list[str],
    *,
    environment: dict[str, str],
    cwd: Path,
    trace: Path | None = None,
    strace: str | None = None,
    timeout=None,
    progress=None,
) -> subprocess.CompletedProcess:
    """Verify inherited confinement, then own the complete client process lifetime.

    Linux Channels alone requests tracing for its original-hook/worker exit
    ordering oracle. Network confinement never depends on parsing syscall text.
    """
    from tests.support.workspace import Processes, Workspace

    verify_isolation()
    if sys.platform not in {"linux", "darwin"}:
        raise IsolationUnavailable("native client confinement requires Linux or macOS")
    command = argv
    if strace is not None:
        if sys.platform != "linux" or trace is None:
            raise IsolationUnavailable("lifecycle tracing requires Linux and an output path")
        command = [
            strace,
            "-f",
            "-qq",
            "-v",
            "-e",
            "trace=connect,sendto,sendmsg,sendmmsg",
            "-s",
            "0",
            "-o",
            str(trace),
            "--",
            *argv,
        ]
    with tempfile.TemporaryDirectory(prefix="owned-", dir=cwd) as temporary:
        workspace = Workspace(Path(temporary))
        workspace.work, workspace.environment = cwd, environment
        owned = Processes(workspace)
        result = owned.capture(
            command, timeout=timeout, **({"progress": progress} if progress else {})
        )
        if strace is not None and not trace.is_file():
            raise IsolationUnavailable("native lifecycle trace was not produced")
    return subprocess.CompletedProcess(argv, result.returncode, result.stdout, result.stderr)
