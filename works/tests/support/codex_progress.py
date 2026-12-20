"""Optional closed checkpoints in existing Mac Codex fixture reports only."""

import hashlib
import json
import os
import re
import stat
import sys
from contextlib import suppress
from pathlib import Path

LIMIT = 16 * 1024
# Match the existing native exporter file bound; checkpoint/output limits stay small.
DIAGNOSTIC_LIMIT = 8 * 1024**2
STAGES = {
    "capsule": frozenset(
        {
            "setup",
            "provider_start",
            "configuration",
            "controller_wait",
            "provider_teardown",
            "oracles",
            "final_exports",
            "proxy_teardown",
        }
    ),
    "controller": frozenset(
        {
            "setup",
            "view_new_a",
            "view_new_b",
            "view_resume_a",
            "view_import_c",
            "cli",
            "wait",
            "message",
            "timer_start",
            "normal_close",
            "import_write",
            "history_read",
            "uncertain_send",
            "before_cleanup_export",
            "cleanup",
            "after_cleanup_export",
        }
    ),
}
FILES = {"capsule": "report.json", "controller": "controller.json"}


# New failure observations stay bounded closed lines; no new history/proof schema.
WORKER_STOP_PATTERNS = {
    "last_retained_worker_stop_failure": re.compile(
        rb"^git-harness: Codex original-owner worker stop failed \("
        rb"launcher_pid=([1-9][0-9]{0,9}), "
        rb"exception_class=(GitHarnessError|HistoryConflict|OSError|ValueError|RuntimeError|"
        rb"FileNotFoundError|PermissionError|TimeoutError|FileExistsError|NotADirectoryError|"
        rb"IsADirectoryError|unknown), exception_code=(unknown|[0-6]), "
        rb"exception_file=(unknown|[A-Za-z_][A-Za-z_0-9]{0,76}\.py), "
        rb"exception_function=([A-Za-z_][A-Za-z_0-9]{0,79}), "
        rb"exception_line=(unknown|[1-9][0-9]{0,5}|1000000)\)$",
        re.M,
    ),
    "last_retained_worker_stop_refusal": re.compile(
        rb"^git-harness: worker stop refused \(launcher_pid=([1-9][0-9]{0,9}), "
        rb"kind=(watchers|timers), reason=(inspection_unknown|status_unknown|owner_pid|"
        rb"identity_registration_or_deadline|process_exception|create_time_mismatch|cmdline_empty|"
        rb"cmdline_mismatch|registration_changed|deadline_expired), "
        rb"worker_pid=(unknown|[1-9][0-9]{0,9}), "
        rb"worker_birth=(unknown|[0-9]{1,12}(?:\.[0-9]{1,9})?), state=(unknown|running), "
        rb"exception_class=(none|unknown|AccessDenied|TimeoutExpired|GitHarnessError|HistoryConflict|"
        rb"KeyError|OSError|FileNotFoundError|PermissionError|TimeoutError), "
        rb"exception_errno=(unknown|-?[0-9]{1,4})\)$",
        re.M,
    ),
}


def exported_close_details(path):
    """Informative retained target diagnostics, never attributed to one launch."""
    try:
        with path.open("rb") as stream:
            raw = stream.read(DIAGNOSTIC_LIMIT + 1)
    except OSError:
        return {"status": "unavailable"}
    if len(raw) > DIAGNOSTIC_LIMIT:
        return {"status": "oversize"}
    result = {"status": "present"}
    for key, marker in {
        "owner_stop_warning": b"git-harness: Codex original-owner worker stop failed",
        "final_sync_warning": b"git-harness: Codex final history sync failed",
        "shutdown_uncertain_warning": b"git-harness: Codex shutdown is uncertain",
    }.items():
        result[key] = any(line.startswith(marker) for line in raw.splitlines())
    shutdown = re.findall(
        rb"^git-harness: Codex shutdown is uncertain "
        rb"\(tui_stop=(True|False|None), backend_stop=(True|False|None), "
        rb"final_sync=(True|False|None), backend_reaped=(True|False), "
        rb"backend_returncode=(unknown|-?[0-9]{1,3})\)$",
        raw,
        re.M,
    )
    if shutdown:
        tui, backend, final, reaped, code = shutdown[-1]
        result["last_retained_shutdown"] = {
            "tui_stop": {b"True": True, b"False": False, b"None": None}[tui],
            "backend_stop": {b"True": True, b"False": False, b"None": None}[backend],
            "final_sync": {b"True": True, b"False": False, b"None": None}[final],
            "backend_reaped": reaped == b"True",
            "backend_returncode": None if code == b"unknown" else int(code),
        }
    failures = re.findall(
        rb"^git-harness: Codex final history sync failed "
        rb"\(exception_class=(GitHarnessError|HistoryConflict|OSError|ValueError|RuntimeError|"
        rb"FileNotFoundError|PermissionError|TimeoutError|FileExistsError|NotADirectoryError|"
        rb"IsADirectoryError|unknown), exception_code=(unknown|[0-6]), "
        rb"exception_file=(unknown|[A-Za-z_][A-Za-z_0-9]{0,76}\.py), "
        rb"exception_function=([A-Za-z_][A-Za-z_0-9]{0,79}), "
        rb"exception_line=(unknown|[1-9][0-9]{0,5}|1000000)\)$",
        raw,
        re.M,
    )
    if failures:
        kind, code, filename, function, line = failures[-1]
        result["last_retained_final_sync_failure"] = {
            "class": kind.decode(),
            "code": None if code == b"unknown" else int(code),
            "file": filename.decode(),
            "function": function.decode(),
            "line": None if line == b"unknown" else int(line),
        }
    for key, pattern in WORKER_STOP_PATTERNS.items():
        matches = list(pattern.finditer(raw))
        if matches:
            result[key] = matches[-1].group().decode("ascii")
    return closed_retained_diagnostics({"target_a": result})["target_a"]


def closed_retained_diagnostics(value):
    if type(value) is not dict:
        return {}
    result = {}
    for label in ("target_a", "target_b", "target_c"):
        record = value.get(label)
        if (
            type(record) is not dict
            or type(record.get("status")) is not str
            or record["status"] not in {"present", "unavailable", "oversize"}
        ):
            continue
        clean = {"status": record["status"]}
        if record["status"] == "present":
            for key in ("owner_stop_warning", "final_sync_warning", "shutdown_uncertain_warning"):
                if type(record.get(key)) is bool:
                    clean[key] = record[key]
            shutdown = record.get("last_retained_shutdown")
            if (
                type(shutdown) is dict
                and set(shutdown)
                == {
                    "tui_stop",
                    "backend_stop",
                    "final_sync",
                    "backend_reaped",
                    "backend_returncode",
                }
                and all(
                    v is None or type(v) is bool
                    for k, v in shutdown.items()
                    if k in {"tui_stop", "backend_stop", "final_sync"}
                )
                and type(shutdown["backend_reaped"]) is bool
                and (
                    shutdown["backend_returncode"] is None
                    or type(shutdown["backend_returncode"]) is int
                    and -255 <= shutdown["backend_returncode"] <= 255
                )
            ):
                clean["last_retained_shutdown"] = dict(shutdown)
            failure = record.get("last_retained_final_sync_failure")
            if (
                type(failure) is dict
                and set(failure) == {"class", "code", "file", "function", "line"}
                and type(failure["class"]) is str
                and failure["class"]
                in {
                    "GitHarnessError",
                    "HistoryConflict",
                    "OSError",
                    "ValueError",
                    "RuntimeError",
                    "FileNotFoundError",
                    "PermissionError",
                    "TimeoutError",
                    "FileExistsError",
                    "NotADirectoryError",
                    "IsADirectoryError",
                    "unknown",
                }
                and (
                    failure["code"] is None
                    or type(failure["code"]) is int
                    and 0 <= failure["code"] <= 6
                )
                and type(failure["file"]) is str
                and re.fullmatch(r"unknown|[A-Za-z_][A-Za-z_0-9]{0,76}\.py", failure["file"])
                and type(failure["function"]) is str
                and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,79}", failure["function"])
                and (
                    failure["line"] is None
                    or type(failure["line"]) is int
                    and 0 < failure["line"] <= 1000000
                )
            ):
                clean["last_retained_final_sync_failure"] = dict(failure)
            for key, pattern in WORKER_STOP_PATTERNS.items():
                fact = record.get(key)
                if (
                    type(fact) is str
                    and fact.isascii()
                    and len(fact) <= 1024
                    and pattern.fullmatch(fact.encode("ascii"))
                ):
                    clean[key] = fact
        result[label] = clean
    return result


def ordinary_startup_details(
    name, process, endpoint, requested_sid, status, transcript, *, readiness=None
):
    """Captured private-backend wait facts; an incomplete snapshot is not a failure."""
    from tests.support.native_isolation import _closed_codex_diagnostic_text

    raw = bytes(transcript)
    text = raw[-65536:].decode(errors="replace")
    text = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text)
    text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)
    text = "\n".join(text.splitlines()[-8:])
    return closed_ordinary_startup(
        dict(
            view=name,
            stage="private_backend_confirmation",
            process=process,
            endpoint_sha256=hashlib.sha256(str(endpoint).encode()).hexdigest(),
            requested_sid=requested_sid,
            wait_status=status,
            exit=os.waitstatus_to_exitcode(status) if status is not None else None,
            output_bytes=len(raw),
            output_sha256=hashlib.sha256(raw).hexdigest(),
            output=_closed_codex_diagnostic_text(text),
            readiness=readiness,
            endpoint_state=ordinary_endpoint_state(endpoint),
        )
    )


def ordinary_endpoint_state(endpoint):
    """Observed state of this fixture's exact locator; never session authority."""
    from git_harness.harnesses.codex.api import APIError
    from git_harness.harnesses.codex.owned import _physical

    endpoint = Path(endpoint)
    try:
        physical = _physical(endpoint)
    except (OSError, ValueError, APIError):
        physical = None
    result = dict(
        alias_exists=None,
        is_symlink=None,
        is_socket=None,
        readlink_matches_physical=None,
        physical_exists=None,
    )
    try:
        alias = endpoint.lstat()
        result.update(
            alias_exists=True,
            is_symlink=stat.S_ISLNK(alias.st_mode),
            is_socket=stat.S_ISSOCK(alias.st_mode),
        )
        if result["is_symlink"] and physical is not None:
            result["readlink_matches_physical"] = os.readlink(endpoint) == str(physical)
    except FileNotFoundError:
        result["alias_exists"] = False
    except OSError:
        pass
    if physical is None:
        return result
    try:
        physical.lstat()
        result["physical_exists"] = True
    except FileNotFoundError:
        result["physical_exists"] = False
    except OSError:
        pass
    return result


def closed_ordinary_startup(value):
    """Only the fixture's pre-confirmation view/process/output diagnostic."""
    from tests.support.native_isolation import _closed_codex_diagnostic_text

    fields = (
        "view",
        "stage",
        "process",
        "endpoint_sha256",
        "requested_sid",
        "wait_status",
        "exit",
        "output_bytes",
        "output_sha256",
        "output",
    )
    if type(value) is not dict or not set(fields).issubset(value):
        return None
    process = value.get("process")
    sid = value.get("requested_sid")
    status = value.get("wait_status")
    code = value.get("exit")
    if not (
        value.get("view") in ("ordinary-fresh", "ordinary-resume")
        and value.get("stage") == "private_backend_confirmation"
        and type(process) is dict
        and set(process) == {"pid", "created_at"}
        and type(process["pid"]) is int
        and process["pid"] > 0
        and type(process["created_at"]) in (int, float)
        and 0 < process["created_at"] < 1e12
        and (
            sid is None
            or type(sid) is str
            and re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", sid)
        )
        and (status is None or type(status) is int and 0 <= status <= 65535)
        and (code is None or type(code) is int and -255 <= code <= 255)
        and type(value.get("output_bytes")) is int
        and value["output_bytes"] >= 0
        and all(
            type(value.get(k)) is str and re.fullmatch(r"[0-9a-f]{64}", value[k])
            for k in ("endpoint_sha256", "output_sha256")
        )
        and type(value.get("output")) is str
        and len(value["output"].encode()) <= 2048
    ):
        return None
    try:
        if (os.waitstatus_to_exitcode(status) if status is not None else None) != code:
            return None
    except ValueError:
        return None
    result = {
        **{key: value[key] for key in fields},
        "process": dict(process),
        "output": _closed_codex_diagnostic_text(value["output"]),
    }
    result.update(closed_startup_state(value))
    return result


def closed_startup_state(value):
    result = {}
    readiness = value.get("readiness")
    if (
        type(readiness) is dict
        and readiness.get("stage")
        in ("connect", "peer_identity", "endpoint_identity", "daemon_capture", "server_check")
        and type(readiness.get("attempts")) is int
        and readiness["attempts"] >= 0
        and type(readiness.get("connect_succeeded")) is bool
    ):
        result["readiness"] = {
            key: readiness[key] for key in ("stage", "attempts", "connect_succeeded")
        }
        kind = readiness.get("error_class")
        if kind in (
            "FileNotFoundError",
            "ConnectionRefusedError",
            "PermissionError",
            "OSError",
            "APIError",
            "AssertionError",
            "NoSuchProcess",
            "ValueError",
            "JSONDecodeError",
        ):
            result["readiness"]["error_class"] = kind
        errno = readiness.get("errno")
        if errno is None or type(errno) is int and -9999 <= errno <= 9999:
            result["readiness"]["errno"] = errno
    endpoint_state = value.get("endpoint_state")
    if type(endpoint_state) is dict:
        result["endpoint_state"] = {
            key: endpoint_state[key]
            for key in (
                "alias_exists",
                "is_symlink",
                "is_socket",
                "readlink_matches_physical",
                "physical_exists",
            )
            if endpoint_state.get(key) is None or type(endpoint_state.get(key)) is bool
            if key in endpoint_state
        }
    return result


def closed_provider_failure(value):
    """The first saved request rejection, never its payload, identity or path."""
    if not (
        type(value) is dict and type(value.get("sequence")) is int and 1 <= value["sequence"] <= 12
    ):
        return None
    classes = {
        "AssertionError",
        "ValueError",
        "TypeError",
        "KeyError",
        "RuntimeError",
        "OSError",
        "FileNotFoundError",
        "PermissionError",
        "BrokenPipeError",
        "ConnectionResetError",
        "GitHarnessError",
        "HistoryConflict",
    }
    reasons = {
        "unexpected fixture model/stream/body": "model_stream_body",
        "unrecognized input shape": "input_shape",
        "missing last user": "missing_user",
        "unrecognized last user message": "user_message_shape",
        "unrecognized last user content": "user_content_shape",
        "missing client metadata": "missing_metadata",
        "inconsistent request identity": "request_identity",
        "inconsistent turn metadata": "turn_identity",
        "unrecognized turn metadata": "turn_metadata_shape",
        "no current fixture root captured": "missing_root",
        "unknown current-user/source/schema/root combination": "user_source_schema_root",
        "duplicate or excess main request": "main_admission",
        "excess auxiliary title request": "title_admission",
    }
    # Exact static fixture messages only; arbitrary exception text stays private.
    errors = {
        repr(error(message)): reason
        for message, reason in reasons.items()
        for error in (ValueError, AssertionError)
    }
    kind = value.get("error_type")
    if kind is None and type(value.get("error")) is str:
        kind = value["error"].partition("(")[0]
    reason = value.get("reason")
    if type(reason) is not str or reason not in reasons.values():
        reason = errors.get(value.get("error")) if type(value.get("error")) is str else None
    return {
        "sequence": value["sequence"],
        "stage": value.get("stage")
        if value.get("stage") in ("root_lookup", "recognition", "admission", "response")
        else "unknown",
        "error_type": kind if type(kind) is str and kind in classes else "unknown",
        "reason": reason or "unknown",
    }


def closed_controller_details(value):
    """Closed pre-cleanup facts, never controller completion or raw error text."""
    if type(value) is not dict:
        return {}
    details = {}
    if failure := closed_provider_failure(value.get("first_provider_failure")):
        details["first_provider_failure"] = failure
    result = value.get("result_before_cleanup")
    if type(result) is str and result in {"passed", "failed"}:
        details["result_before_cleanup"] = result
    error = value.get("error_type")
    if type(error) is str and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,63}", error):
        details["error_type"] = error
    frames = value.get("frames")
    if type(frames) is list and len(frames) <= 4:
        valid = []
        for frame in frames:
            if (
                type(frame) is dict
                and set(frame) == {"file", "line", "function"}
                and type(frame["file"]) is str
                and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,75}\.py", frame["file"])
                and type(frame["line"]) is int
                and 0 < frame["line"] <= 1000000
                and type(frame["function"]) is str
                and re.fullmatch(r"[A-Za-z_<>][A-Za-z_0-9<>]{0,79}", frame["function"])
            ):
                valid.append(frame)
        if valid:
            details["frames"] = valid
    counts = value.get("counts")
    if type(counts) is dict:
        valid = {
            key: count
            for key, count in counts.items()
            if key in {"views", "commands", "known_native", "known_workers", "forced_cleanup"}
            and type(count) is int
            and 0 <= count <= 1000000
        }
        if valid:
            details["counts"] = valid
    view = value.get("last_view")
    if type(view) is dict:
        valid = {}
        if "exit" in view and (
            view["exit"] is None or type(view["exit"]) is int and -255 <= view["exit"] <= 255
        ):
            valid.update(exit=view["exit"], exit_known=view["exit"] is not None)
        expected = view.get("expected_exit")
        if type(expected) is int and -255 <= expected <= 255:
            valid["expected_exit"] = expected
        for key in ("quit_echo_observed", "quit_enter_sent"):
            if type(view.get(key)) is bool:
                valid[key] = view[key]
        warnings = view.get("warnings")
        if type(warnings) is dict:
            flags = {
                key: flag
                for key, flag in warnings.items()
                if key in {"owner_stop_warning", "final_sync_warning", "shutdown_uncertain_warning"}
                and type(flag) is bool
            }
            if flags:
                valid["warnings"] = flags
        valid.update(closed_startup_state(view))
        startup = closed_ordinary_startup(view.get("startup_failure"))
        if startup is not None:
            valid["startup_failure"] = startup
        if valid:
            details["last_view"] = valid
    return details


def controller_details(report):
    """Project only already constructed state; no process, file or Native query."""
    if type(report) is not dict:
        return {}
    details = {"result_before_cleanup": report.get("result")}
    if "first_provider_failure" in report:
        details["first_provider_failure"] = report["first_provider_failure"]
    error = report.get("error")
    if type(error) is str:
        kind = re.match(r"[A-Za-z_][A-Za-z_0-9]{0,63}", error[:128])
        if kind:
            details["error_type"] = kind.group()
    trace = report.get("traceback")
    if type(trace) is str:
        details["frames"] = [
            {"file": Path(path).name, "line": int(line), "function": name}
            for path, line, name in re.findall(
                r'File "([^"\n]+)", line (\d+), in ([\w<>]+)', trace[-65536:]
            )[-4:]
        ]
    details["counts"] = {
        key: len(value)
        for key in ("views", "commands", "known_native", "known_workers", "forced_cleanup")
        if type(value := report.get(key)) is list
    }
    views = report.get("views")
    if type(views) is list and views and type(views[-1]) is dict:
        view = views[-1]
        details["last_view"] = {"expected_exit": view.get("expected_close_exit")}
        if "exit" in view:
            details["last_view"]["exit"] = view["exit"]
        for key in ("readiness", "endpoint_state"):
            if key in view:
                details["last_view"][key] = view[key]
        if "startup_failure" in view:
            details["last_view"]["startup_failure"] = view["startup_failure"]
        if "close_warnings" in view:
            details["last_view"]["warnings"] = view["close_warnings"]
        for key in ("quit_echo_observed", "quit_enter_sent"):
            if key in view:
                details["last_view"][key] = view[key]
    return closed_controller_details(details)


def checkpoint(output, scope, stage, *, report=None):
    """Reaching a code point proves neither its operation nor a test completed."""
    if sys.platform != "darwin":
        return
    with suppress(Exception):
        if stage in STAGES[scope]:
            value = {"incomplete": True, "stage": stage}
            if scope == "controller" and (details := controller_details(report)):
                value["prior"] = details
            from git_harness.session import atomic_json

            encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
            assert len(encoded.encode()) <= LIMIT
            atomic_json(output / FILES[scope], value)
            path = os.environ.get("GIT_HARNESS_NATIVE_PROGRESS_REPORT")
            case = {
                "codex-evidence": "codex-managed",
                "codex-ordinary-evidence": "codex-ordinary",
            }.get(output.name)
            if path and case:
                from scripts.run_native import write_incomplete_report

                write_incomplete_report(
                    path,
                    case,
                    scope + "-" + stage,
                    controller=value.get("prior"),
                    manifest=os.environ.get("GIT_HARNESS_NATIVE_MANIFEST"),
                )


def _read(path, root):
    """Bound an optional existing regular JSON file; never wait on FIFO/EOF."""
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        return None
    descriptor = os.open(resolved, os.O_RDONLY | os.O_NONBLOCK)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
            return None
        data = os.read(descriptor, LIMIT + 1)
        if len(data) > LIMIT:
            return None
        return json.loads(data)
    finally:
        os.close(descriptor)


def recover(temporary):
    """Preserve only allowlisted facts before the runner removes its TMPDIR."""
    cases = []
    with suppress(Exception):
        root = Path(temporary).resolve()
        outputs = {
            path.resolve()
            for pattern in (
                "native-tests-*/test_owned_core_composition*/codex-evidence",
                "native-tests-*/test_ordinary_shared_daemon*/codex-ordinary-evidence",
            )
            for path in root.glob(pattern)
        }
        if len(outputs) > 11:
            return []
        for output in sorted(outputs):
            if not output.is_relative_to(root):
                continue
            case = {}
            for scope, filename in FILES.items():
                with suppress(Exception):
                    value = _read(output / filename, root)
                    if (
                        type(value) is dict
                        and value.get("incomplete") is True
                        and type(value.get("stage")) is str
                        and value["stage"] in STAGES[scope]
                    ):
                        case[scope] = {"incomplete": True, "stage": value["stage"]}
                        if scope == "controller" and (
                            details := closed_controller_details(value.get("prior"))
                        ):
                            case[scope]["prior"] = details
            with suppress(Exception):
                value = _read(output / "provider-state.json", root)
                if type(value) is dict and all(
                    type(value.get(key)) is list for key in ("main", "title", "unknown")
                ):
                    counts = {key: len(value[key]) for key in ("main", "title", "unknown")}
                    if counts["main"] <= 6 and counts["title"] <= 6 and sum(counts.values()) <= 12:
                        case["recognized_requests"] = counts
            if case:
                if output.name == "codex-ordinary-evidence":
                    case["fixture_mode"] = "ordinary"
                cases.append(case)
    return cases
