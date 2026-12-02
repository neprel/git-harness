"""No-model setup and one owned catalog read; select a test alternate from actual Native data."""

import hashlib
import json
import os
import re
import sqlite3
import time
import traceback
from contextlib import closing
from pathlib import Path

import psutil
import semantic_probe as semantic
from right_probe import (
    CLIENT,
    OUTPUT,
    ROOT,
    composer_candidate,
    consent,
    diagnostic,
    read_cursor,
    redact,
)

from git_harness.activation import Budget
from git_harness.harnesses.antigravity import native, runtime
from git_harness.harnesses.antigravity.wire import fields, one
from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner, process_alive


def failure_details(error, environment):
    """Bounded reason and source locations only; never locals or source lines."""
    frames = traceback.StackSummary.extract(
        traceback.walk_tb(error.__traceback__), lookup_lines=False, capture_locals=False
    )[-8:]
    return {
        "error_type": type(error).__name__,
        "error_reason": redact(native._redact(str(error), environment)),
        "error_locations": [
            {"file": Path(frame.filename).name, "function": frame.name, "line": frame.lineno}
            for frame in frames
        ],
    }


def catalog_facts(body, selected):
    """Only wire counts and bounded known built-in model facts; never raw entries."""

    def builtin(value):
        if not isinstance(value, bytes):
            return None
        text = value.decode("utf-8", errors="replace")
        return (
            text
            if re.fullmatch(r"gemini-[a-z0-9.-]{1,100}|MODEL_PLACEHOLDER_M[0-9]{1,8}", text)
            else None
        )

    rows = fields(body)
    shape = {}
    entries = []
    matches = 0
    total = 0
    for number, kind, value in rows:
        key = f"{number}:{kind}"
        shape[key] = shape.get(key, 0) + 1
        if (number, kind) != (1, 2):
            continue
        total += 1
        item = fields(value)
        raw_id = one(item, 21, 2, required=False)
        matches += raw_id == selected.encode("utf-8")
        identifier = builtin(raw_id)
        raw_label = one(item, 1, 2, required=False)
        label = raw_label.decode("utf-8", errors="replace") if raw_label else ""
        if not re.fullmatch(
            r"Gemini [0-9.]+ (?:Flash|Pro)(?: \((?:Low|Medium|High|Minimal)\))?", label
        ):
            label = None
        if (identifier is None and label is None) or len(entries) >= 64:
            continue
        raw_choice = one(item, 2, 2, required=False)
        choice = fields(raw_choice) if raw_choice is not None else ()
        entries.append(
            {
                "id": identifier,
                "label": label,
                "disabled": one(item, 4, 0, required=False),
                "model": one(choice, 1, 0, required=False),
                "alias": one(choice, 2, 0, required=False),
            }
        )
    return {
        "selected_builtin_id": builtin(selected.encode("utf-8")),
        "selected_builtin_label": selected
        if re.fullmatch(
            r"Gemini [0-9.]+ (?:Flash|Pro)(?: \((?:Low|Medium|High|Minimal)\))?", selected
        )
        else None,
        "top_level_wire_counts": dict(sorted(shape.items())[:64]),
        "client_config_count": total,
        "selected_exact_match_count": matches,
        "builtin_model_facts": entries,
    }


def alternate_model(catalog, selected):
    # Only actual advertised Native IDs on the single fixed mock Gemini base.
    # No guessed preset, fallback, inference or cross-provider choice.
    current = fields(one(fields(native._catalog_config(catalog, selected)), 1, 2))
    current_id = one(current, 28, 2).decode("utf-8")
    ids = []
    for n, k, v in fields(catalog):
        if (n, k) != (1, 2):
            continue
        item = fields(v)
        raw = one(item, 21, 2, required=False)
        if raw is None:
            continue
        value = raw.decode("utf-8")
        if value != current_id and value.startswith("gemini-3.8-flash-"):
            try:
                config = native._catalog_config(catalog, value)
            except (ValueError, TypeError):
                continue
            planner = fields(one(fields(config), 1, 2))
            ids.append((value, one(planner, 1, 0)))
    if not ids:
        raise ValueError("no advertised alternate on the fixed Gemini mock base")
    value, number = sorted(ids)[0]
    return {"id": value, "plan_model": number}


def read_test_catalog(process, identity, target, value, deadline, report):
    # Empty Native ID grants NO Core session or writer authority. This stand-in
    # only reuses the existing native client's exact owned-listener checks.
    session = NativeSession(
        "antigravity",
        "",
        ROOT / "work",
        owner=RuntimeOwner("", identity, "test-readonly-catalog"),
    )
    report["stage"] = "catalog_original_owner"
    if not native._same(process, session):
        raise ValueError("original setup process changed")
    executable = Path(process.exe())
    assert hashlib.sha256(executable.read_bytes()).hexdigest() == native.PIN
    environment = process.environ()
    home = Path(value["home"])
    assert environment["HOME"] == str(home)
    selected = value.get("model_id")
    assert isinstance(selected, str) and selected
    report["stage"] = "catalog_owned_endpoint"
    address = native._address(process, session, home)
    port = int(address.rsplit(":", 1)[1])
    hosts = sorted(
        {
            row.laddr.ip
            for row in process.net_connections(kind="inet")
            if row.status == psutil.CONN_LISTEN and row.laddr.port == port
        },
        key=lambda item: (":" in item, item),
    )
    assert hosts and all(__import__("ipaddress").ip_address(item).is_loopback for item in hosts)
    report["stage"] = "catalog_read"
    started, body = native._unary(
        hosts[0],
        port,
        environment["ANTIGRAVITY_CSRF_TOKEN"],
        native._MODEL_CONFIG,
        b"",
        Budget(min(2, deadline - time.monotonic())),
    )
    assert started and body is not None
    report["catalog_facts"] = catalog_facts(body, selected)
    report["stage"] = "catalog_alternate_selection"
    chosen = alternate_model(body, selected)
    report["stage"] = "catalog_original_owner_recheck"
    after = runtime._json(runtime._view_path(target, identity))
    assert all(
        after.get(key) == value.get(key)
        for key in ["native_id", "process", "home", "target", "generation", "cwd", "model_id"]
    ) and native._same(process, session)
    config = fields(one(fields(native._catalog_config(body, selected)), 1, 2))
    return {
        "initial_model": {
            "id": one(config, 28, 2).decode("utf-8"),
            "plan_model": one(config, 1, 0),
        },
        "next_model": chosen,
        "next_model_label": next(
            (one(fields(v), 1, 2, required=False) or b"").decode("utf-8")
            for n, k, v in fields(body)
            if (n, k) == (1, 2)
            and one(fields(v), 21, 2, required=False) == chosen["id"].encode("utf-8")
        ),
        "catalog_read_confirmed": True,
    }


def executor_model(path):
    """Only selected enum/name facts from the completed known receiving test DB."""
    with (
        closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.1)) as source,
        closing(sqlite3.connect(":memory:")) as backup,
    ):
        source.execute("PRAGMA trusted_schema=OFF")
        source.backup(backup)
        row = backup.execute(
            "SELECT data FROM executor_metadata ORDER BY idx DESC LIMIT 1"
        ).fetchone()
    if row is None:
        raise ValueError("receiving executor metadata is missing")
    config = fields(one(fields(row[0]), 10, 2))
    planner = fields(one(config, 1, 2))
    return {"id": one(planner, 28, 2).decode("utf-8"), "plan_model": one(planner, 1, 0)}


def initialize(environment, target, selector, deadline, provider):
    from tests.native.claude.channel_controller import View

    report = {"stage": "normal_setup", "actions": [], "initialized": False, "model_calls": 0}
    view = View([str(CLIENT), "--model", selector], environment, ROOT / "work")
    identity = ProcessIdentity(view.pid, view.birth)
    report["owner"] = {"pid": view.pid, "created_at": view.birth}
    (ROOT / "owner.json").write_text(json.dumps({"pid": view.pid, "birth": view.birth}))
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
            action = consent(frame, report["actions"])
            if action:
                report["actions"].append(action)
                if action in ("terms_focus", "terms_right"):
                    key = b"\x1b[B" if action == "terms_focus" else b"\x1b[C"
                    assert os.write(view.master, key) == len(key)
                else:
                    view.write(b"\r")
                continue
            assert provider.main == 0 and not provider.rejected
            locator = runtime._view_path(target, identity)
            if not locator.exists() or not composer_candidate(frame):
                continue
            value = runtime._json(locator)
            if value["native_id"] != "" or value["state"] != "idle":
                continue
            cursor = read_cursor(view.renderer, report)
            if (
                {"theme", "terms", "trust"}.issubset(report["actions"])
                and view.renderer.capture() == frame
                and semantic.composer(frame, cursor, view.output, "")
                and "TASK026_USER_STATUS" in frame
                and value["process"] == report["owner"]
                and value["home"] == environment["HOME"]
                and value["target"] == str(target.path)
            ):
                report.update(
                    read_test_catalog(
                        psutil.Process(view.pid), identity, target, value, deadline, report
                    )
                )
                assert report["initial_model"]["id"] != report["next_model"]["id"]
                report["stage"] = "setup_complete"
                report["initialized"] = True
                break
    except Exception as error:
        report.update(failure_details(error, environment))
    finally:
        report["last_frame"] = diagnostic(latest)
        report["forced"] = view.close()
        report["exit"] = view.status
        report["model_calls"] = provider.main
        OUTPUT.joinpath("initialization.json").write_text(json.dumps(report, indent=2))
    if (
        not report["initialized"]
        or report.get("error_type")
        or process_alive(identity) is not False
    ):
        raise RuntimeError("normal no-model profile initialization did not complete")
    return identity, report
