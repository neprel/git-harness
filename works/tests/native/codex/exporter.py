"""Fixture-only exports and closed ordering facts; no native operation is invoked."""

import hashlib
import json
import os
import stat
from pathlib import Path

from tests.support.native_isolation import closed_codex_hook_commands

MAX_FILE_BYTES = 8 * 1024**2


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def hook_command_outcomes(path):
    """Project bounded existing native span CLOSE records, never raw context."""
    limit = MAX_FILE_BYTES
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                return None
            data = stream.read(limit + 1)
        if len(data) > limit:
            return None
        text = data.decode("utf-8")
    except (OSError, UnicodeError):
        return None
    rows = []
    for line in text.splitlines(keepends=True):
        if not line.endswith("\n") or len(line) > 8192:
            continue
        try:
            record = json.loads(line, object_pairs_hook=_unique_fields)
        except (ValueError, RecursionError):
            continue
        if not isinstance(record, dict):
            continue
        fields, span = record.get("fields"), record.get("span")
        if (
            record.get("target") != "codex_hooks::engine::command_runner"
            or record.get("level") != "TRACE"
            or not isinstance(fields, dict)
            or fields.get("message") != "close"
            or not isinstance(span, dict)
            or set(span)
            != {
                "name",
                "hook.event_name",
                "hook.handler_type",
                "hook.execution_mode",
                "hook.scope",
                "hook.source",
                "hook.display_order",
                "hook.timeout_sec",
                "hook.command_outcome",
            }
            or span["name"] != "codex.hooks.command"
            or span["hook.handler_type"] != "command"
            or span["hook.execution_mode"] != "sync"
            or span["hook.scope"] != "thread"
            or type(span["hook.timeout_sec"]) is not int
            or span["hook.timeout_sec"] not in {3, 15}
        ):
            continue
        row = {
            key: span["hook." + key]
            for key in (
                "event_name",
                "source",
                "display_order",
                "command_outcome",
            )
        }
        if closed_codex_hook_commands([row]) is not None:
            rows.append(row)
            if len(rows) > 32:
                return None
    return rows


def export_roots(roots, destination, *, max_bytes=32 * 1024**2, max_file=MAX_FILE_BYTES):
    """Copy regular files of explicitly supplied private fixture roots without following links.

    A running SQLite/rollout export is evidence, not an atomic history snapshot.
    The caller must record export errors and must not turn a failed run into a pass.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    records = []
    total = 0
    for label, raw_root in roots.items():
        assert label and Path(label).name == label and label not in {".", ".."}
        root = Path(raw_root)
        assert root.is_absolute() and not root.is_symlink()
        assert not destination.is_relative_to(root), "evidence must be outside exported roots"
        if not root.exists():
            records.append({"root": label, "result": "absent"})
            continue
        assert root.is_dir()
        for directory, children, files in os.walk(root, followlinks=False):
            # Record directory links too, then keep os.walk from descending them.
            links = [name for name in children if (Path(directory) / name).is_symlink()]
            children[:] = sorted(name for name in children if name not in links)
            for name in sorted(files + links):
                path = Path(directory) / name
                relative = path.relative_to(root)
                record = {"root": label, "path": relative.as_posix()}
                records.append(record)
                try:
                    if path.name in {
                        "auth.json",
                        "auth_tokens.json",
                        "authstore.json",
                        ".credentials.json",
                        "credentials.json",
                    }:
                        record["result"] = "authentication_store_excluded"
                        continue
                    info = path.lstat()
                    record.update(mode=stat.S_IMODE(info.st_mode), size=info.st_size)
                    if stat.S_ISLNK(info.st_mode):
                        record.update(result="link_not_followed", target=os.readlink(path))
                        continue
                    if not stat.S_ISREG(info.st_mode):
                        record["result"] = "nonregular_not_read"
                        continue
                    if label == "native" and relative.parts[:3] == (
                        "packages",
                        "app-server-daemon",
                        "releases",
                    ):
                        # Installed application cache is not session state.
                        # Preserve its inventory without copying bundled binaries.
                        record["result"] = "native_tool_cache_excluded"
                        continue
                    if info.st_size > max_file or total + info.st_size > max_bytes:
                        record["result"] = "size_limit_not_read"
                        continue
                    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
                    with os.fdopen(descriptor, "rb") as stream:
                        opened = os.fstat(stream.fileno())
                        assert stat.S_ISREG(opened.st_mode)
                        assert (opened.st_dev, opened.st_ino) == (info.st_dev, info.st_ino)
                        data = stream.read(min(max_file, max_bytes - total) + 1)
                    if len(data) > min(max_file, max_bytes - total):
                        record["result"] = "size_limit_changed_file"
                        continue
                    copied = destination / label / relative
                    copied.parent.mkdir(parents=True, exist_ok=True)
                    copied.write_bytes(data)
                    copied.chmod(0o600)
                    total += len(data)
                    record.update(
                        result="copied",
                        copied_size=len(data),
                        sha256=hashlib.sha256(data).hexdigest(),
                    )
                except (OSError, AssertionError) as error:
                    record.update(result="error", error=repr(error))
    report = {
        "files": records,
        "copied_bytes": total,
        "complete_regular_files": all(
            item["result"]
            in {
                "copied",
                "absent",
                "link_not_followed",
                "nonregular_not_read",
                "authentication_store_excluded",
                "native_tool_cache_excluded",
            }
            for item in records
        ),
        "atomic_snapshot": False,
    }
    (destination / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def export_provider_requests(requests, destination):
    """Preserve complete parsed synthetic JSON and path/sequence; no request headers.

    Parsed JSON preserves the full logical body but is not byte-exact HTTP framing.
    This consumes the existing OfflineProvider.requests list, before container removal.
    """
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    records = []
    for sequence, (path, body) in enumerate(requests, 1):
        data = (json.dumps(body, ensure_ascii=False, indent=2) + "\n").encode()
        name = f"{sequence:02d}.json"
        (destination / name).write_bytes(data)
        records.append(
            {
                "sequence": sequence,
                "http_path": path,
                "file": name,
                "sha256": hashlib.sha256(data).hexdigest(),
            }
        )
    (destination / "manifest.json").write_text(json.dumps(records, indent=2) + "\n")
    return records


def ordinary_gate_observation(controller):
    """Small functional ordering facts for the existing CI observation channel."""
    assert controller["ordinary_shared_daemon_gate"] is True
    assert not controller["forced_cleanup"] and not controller["remaining_known_native"]
    assert len(controller["views"]) == 2
    assert all(item["exit"] == 0 for item in controller["views"])
    after_exit = []
    for view in controller["views"]:
        state = view["after_TUI_exit"]
        assert state["tui_exited"] is True and state["backend_alive"] is True
        activity = state["activity"]
        after_exit.append(
            dict(
                tui_exited=True,
                backend_alive=True,
                native_loaded=state["loaded"],
                activity=activity if activity in {"idle", "active", "notLoaded"} else "unknown",
            )
        )
    assert controller["fixture_daemon_cleanup"]["signal"] == "SIGTERM"
    ordering = controller["ordering"]
    registrations = [
        item
        for item in ordering
        if item["event"] == "canonical_registered" and item.get("view") == "ordinary-fresh"
    ]
    enters = [
        item
        for item in ordering
        if item["event"] == "separate_Enter" and item.get("marker") == "TASK011_CORE_IDLE"
    ]
    queues = [item for item in ordering if item["event"] == "native_queue_admission"]
    assert len(registrations) == len(enters) == len(queues) == 1
    registered = registrations[0]["monotonic_ns"]
    entered, queued = enters[0]["monotonic_ns"], queues[0]["monotonic_ns"]
    assert all(type(value) is int for value in (registered, entered, queued))
    assert entered < registered < queued
    progress = []
    for marker in ("TASK011_CORE_IDLE", "TASK011_CORE_BUSY", "TASK068_ORDINARY"):
        rows = {}
        for event in (
            "Working_while_response_pending",
            "mock_response_release",
            "first_mock_response_write",
            "receiving_turn_completed",
        ):
            selected = [
                item
                for item in controller["ordering"]
                if item["event"] == event and item.get("marker") == marker
            ]
            assert len(selected) == 1
            rows[event] = selected[0]
        working = rows["Working_while_response_pending"]
        pending, visible = working["provider_pending_ns"], working["monotonic_ns"]
        release = rows["mock_response_release"]["monotonic_ns"]
        written = rows["first_mock_response_write"]["write_returned_monotonic_ns"]
        completed = rows["receiving_turn_completed"]["monotonic_ns"]
        assert all(type(value) is int for value in (pending, visible, release, written, completed))
        assert pending <= visible < release <= written <= completed
        if marker == "TASK011_CORE_IDLE":
            assert pending <= registered < release
        if marker == "TASK068_ORDINARY":
            assert queued < release
        digest = working["screen_sha256"]
        assert len(digest) == 64 and all(letter in "0123456789abcdef" for letter in digest)
        progress.append(
            dict(
                marker=marker,
                pending_ns=pending,
                Working_ns=visible,
                release_ns=release,
                write_ns=written,
                completed_ns=completed,
                screen_sha256=digest,
            )
        )
    return dict(
        case="codex-ordinary-shared-daemon",
        gate=True,
        views=2,
        main_turns=3,
        canonical_registration_before_response_release=True,
        queue_admission_and_receiving_turn=True,
        exact_unicode_multiline_from=True,
        ordered_history=True,
        resume_zero_turn=True,
        native_exit_codes=[0, 0],
        product_preserved_shared_daemon=True,
        after_exit=after_exit,
        timing_threshold=None,
        progress=progress,
    )
