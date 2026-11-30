"""Normal Native profile setup with no model prompt or identity manufacture."""

import json
import os
import time

import psutil
import semantic_probe as semantic
from right_probe import CLIENT, OUTPUT, ROOT, composer_candidate, consent, diagnostic, read_cursor

from git_harness.harnesses.antigravity import runtime
from git_harness.processes import ProcessIdentity
from git_harness.session import process_alive


def initialize(environment, target, selector, deadline, provider):
    from tests.native.claude.channel_controller import View

    report = {"actions": [], "initialized": False, "model_calls": 0}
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
                report["initialized"] = True
                break
    except Exception as error:
        report["error_type"] = type(error).__name__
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
