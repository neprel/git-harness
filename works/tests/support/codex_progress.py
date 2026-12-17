"""Optional closed checkpoints in existing Mac Codex fixture reports only."""

import json
import os
import re
import stat
import sys
from contextlib import suppress
from pathlib import Path

LIMIT = 16 * 1024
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


def exported_close_details(path):
    """Informative retained target diagnostics, never attributed to one launch."""
    try:
        with path.open("rb") as stream:
            raw = stream.read(LIMIT + 1)
    except OSError:
        return {"status": "unavailable"}
    if len(raw) > LIMIT:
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
        result[label] = clean
    return result


def closed_controller_details(value):
    """Closed pre-cleanup facts, never controller completion or raw error text."""
    if type(value) is not dict:
        return {}
    details = {}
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
        if valid:
            details["last_view"] = valid
    return details


def controller_details(report):
    """Project only already constructed state; no process, file or Native query."""
    if type(report) is not dict:
        return {}
    details = {"result_before_cleanup": report.get("result")}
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
            encoded = json.dumps(value) + "\n"
            assert len(encoded.encode()) <= LIMIT
            (output / FILES[scope]).write_text(encoded)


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
            for path in root.glob("native-tests-*/test_owned_core_composition*/codex-evidence")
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
                cases.append(case)
    return cases
