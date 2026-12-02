"""Create one explicit fixed-mock receiving reference and verify its selected model.

No importer assumption. Normal first-use prompt is the explicit reference test
conversation, not a hidden discovery prompt. Native bytes contain only this fresh
isolated mock conversation and are checked before export; no profile/config dump.
"""

import hashlib
import json
import os
import re
import sqlite3
import time
from contextlib import closing
from pathlib import Path

import psutil
import semantic_probe as semantic
from busy_only_fixture import REPLY, SEED
from busy_only_history import snapshot
from right_probe import (
    CLIENT,
    OUTPUT,
    ROOT,
    composer_candidate,
    consent,
    diagnostic,
    read_cursor,
)

from git_harness.harnesses.base import ProbeRequest
from git_harness.session import native_session, read_registration, registered_owner


def _checked(raw, token):
    if (
        len(raw) > 2 * 1024 * 1024
        or token.encode() in raw
        or b"Authorization: Bearer " in raw
        or re.search(rb"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", raw)
    ):
        raise ValueError("synthetic native export exceeds scope or contains credential material")
    return raw


def retain(profile, sid, token, prefix="reference"):
    """Only known fresh conversation/summary/cache paths after the owned TUI ends."""
    assert not (profile / "antigravity-oauth-token").exists()
    paths = {
        f"{prefix}-native.db": profile / "conversations" / (sid + ".db"),
        f"{prefix}-summary.db": profile / "conversation_summaries.db",
        f"{prefix}-cache.pb": profile / "jetbox_summaries_proto.pb",
        f"{prefix}-last-conversations.json": profile / "cache/last_conversations.json",
    }
    report = {}
    for name, path in paths.items():
        report[name] = {"exists": path.exists()}
        if not path.exists():
            continue
        assert path.is_file() and not path.is_symlink()
        candidates = {name: _checked(path.read_bytes(), token)}
        if name.endswith(".db"):
            wal = Path(str(path) + "-wal")
            if wal.exists():
                assert wal.is_file() and not wal.is_symlink()
                candidates[name + "-wal"] = _checked(wal.read_bytes(), token)
            with (
                closing(
                    sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)
                ) as source,
                closing(sqlite3.connect(":memory:")) as target,
            ):
                source.execute("PRAGMA trusted_schema=OFF")
                source.backup(target)
                candidates[name.removesuffix(".db") + "-snapshot.db"] = _checked(
                    target.serialize(), token
                )
        for retained, raw in candidates.items():
            with (OUTPUT / retained).open("xb") as stream:
                stream.write(raw)
            report[retained] = {
                "exists": True,
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "credential_check": "passed; generated-token/JWT/bearer absent",
            }
    return report


def create(environment, target, adapter, selector, token, deadline, provider):
    from tests.native.claude.channel_controller import View

    report = {"actions": [], "submission": {}, "completed": False}
    view = View([str(CLIENT), "--model", selector], environment, ROOT / "work")
    report["owner"] = {"pid": view.pid, "birth": view.birth}
    (ROOT / "owner.json").write_text(json.dumps(report["owner"]))
    replies = {
        b"\x1b[?2026$p": b"\x1b[?2026;0$y",
        b"\x1b[?2027$p": b"\x1b[?2027;0$y",
        b"\x1b[?u": b"\x1b[?0u",
    }
    answered, latest = set(), ""
    try:
        while time.monotonic() < deadline and view.status is None:
            view.pump()
            for query, reply in replies.items():
                if query in view.output and query not in answered:
                    assert os.write(view.master, reply) == len(reply)
                    answered.add(query)
            frame = view.screen()
            if not frame:
                continue
            latest = frame
            assert psutil.Process(view.pid).create_time() == view.birth
            action = None if report["submission"] else consent(frame, report["actions"])
            if action:
                report["actions"].append(action)
                if action in ("terms_focus", "terms_right"):
                    key = b"\x1b[B" if action == "terms_focus" else b"\x1b[C"
                    assert os.write(view.master, key) == len(key)
                else:
                    view.write(b"\r")
                continue
            stops = [json.loads(path.read_text()) for path in OUTPUT.glob("hook-Stop-*.json")]
            ids = {
                row["conversation_id"]
                for row in stops
                if row.get("origin_verified") is True
                and row.get("ppid") == view.pid
                and row.get("fully_idle") is True
                and row.get("continuation_active") is False
            }
            if len(ids) == 1 and REPLY in frame:
                # Native hook origin grants only this known synthetic reference
                # snapshot. It never constructs or substitutes Core/send authority.
                sid = next(iter(ids))
                path = ROOT / "home/.gemini/antigravity-cli/conversations" / (sid + ".db")
                try:
                    current = snapshot(path)
                except Exception as error:
                    current = {"snapshot_error_type": type(error).__name__}
                report["native_id"] = sid
                # Wait for actual persisted completion, independently of portable
                # text projection, before ending this owned writer.
                rows = current.get("native_rows", [])
                summary = ROOT / "home/.gemini/antigravity-cli/conversation_summaries.db"
                try:
                    with closing(
                        sqlite3.connect(summary.as_uri() + "?mode=ro", uri=True, timeout=0.1)
                    ) as index:
                        index.execute("PRAGMA trusted_schema=OFF")
                        indexed = (
                            index.execute(
                                "SELECT count(*) FROM conversation_summaries "
                                "WHERE conversation_id=?",
                                (sid,),
                            ).fetchone()[0]
                            == 1
                        )
                except sqlite3.Error:
                    indexed = False
                report["reference_index_persisted"] = indexed
                if not indexed or len(rows) < 2 or any(row.get("status") != 3 for row in rows):
                    report["last_snapshot"] = current
                    continue
                report["codec_verified"] = current.get("codec", {}).get("events") == [
                    {"role": "user", "text": SEED},
                    {"role": "assistant", "text": REPLY},
                ]
                report["core_registered"] = False
                if target.path.exists():
                    data = read_registration(target)
                    owner, alive = registered_owner(target, data)
                    session = native_session(target, data, owner)
                    state = adapter.probe(ProbeRequest(session, 2, registration_path=target.path))
                    report["core_registered"] = (
                        alive is True
                        and owner is not None
                        and owner.process.pid == view.pid
                        and owner.process.created_at == view.birth
                        and session.session_id == sid
                        and state.available is True
                        and state.status.value == "idle"
                    )
                if not report["core_registered"]:
                    continue
                from dataclasses import asdict
                from git_harness.harnesses.antigravity import runtime
                from git_harness.harnesses.antigravity.history import model_from_receiver
                from git_harness.history import HistoryConflict

                try:
                    selected = runtime.selected_model(session, min(2, deadline - time.monotonic()))
                    with (
                        closing(
                            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)
                        ) as source,
                        closing(sqlite3.connect(":memory:")) as backup,
                    ):
                        source.execute("PRAGMA trusted_schema=OFF")
                        source.backup(backup)
                        receiver = model_from_receiver(backup.serialize(), sid, selected)
                    if (
                        runtime.selected_model(session, min(2, deadline - time.monotonic()))
                        != selected
                    ):
                        raise HistoryConflict("receiver model changed during snapshot")
                except HistoryConflict as error:
                    report["model_wait_reason"] = str(error)
                    continue
                report["receiver_model"] = asdict(receiver)
                report.update(completed=True, native_id=sid, snapshot=current)
                break
            if composer_candidate(frame):
                cursor = read_cursor(view.renderer, report)
                if view.renderer.capture() == frame:
                    action = semantic.prior.submit_step(
                        view, frame, cursor, provider, report["submission"], os.write
                    )
                    if action:
                        report["actions"].append(action)
            if provider.refused.is_set():
                raise RuntimeError("strict provider refused reference request")
    except Exception as error:
        report["error_type"] = type(error).__name__
    finally:
        report["last_frame"] = diagnostic(latest)
        report["forced"] = view.close()
        report["exit"] = view.status
        OUTPUT.joinpath("reference-stage.json").write_text(json.dumps(report, indent=2))
    assert not psutil.pid_exists(view.pid) or psutil.Process(view.pid).create_time() != view.birth
    if report.get("native_id"):
        report["retained_files"] = retain(
            ROOT / "home/.gemini/antigravity-cli", report["native_id"], token
        )
    OUTPUT.joinpath("reference-stage.json").write_text(json.dumps(report, indent=2))
    if not report["completed"] or report.get("error_type"):
        raise RuntimeError("native reference did not complete; no resume")
    return report
