"""TASK059 plain configured managed TUI: observe, never repair registration/MCP."""

import hashlib
import json
import os
import sys
import time
from pathlib import Path

import psutil

from git_harness.session import read_registration

# Support imports only; product above stays installed, as in the owning controller.
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tests.native.claude.channel_controller import Scenario, View, process_alive
from tests.native.claude.failure_projection import channel_failure_facts


def main():
    assert os.environ.get("GIT_HARNESS_TASK059_COMPARISON") == "1"
    assert sys.platform == "linux" and Path("/.dockerenv").is_file()
    # The owning capsule verifies isolation before this entire controller is audited.
    case = Scenario(sys.argv[1], sys.argv[2])
    case.report.update(
        research="TASK059-plain",
        views_limit=1,
        events=[],
        workers=0,
        timers=0,
        forced_worker_cleanup=False,
    )
    home = Path(os.environ["CLAUDE_CONFIG_DIR"])
    client = Path(sys.argv[2]).resolve()
    known = {}

    def event(kind, **facts):
        case.report["events"].append(
            dict(kind=kind, monotonic_ns=time.monotonic_ns(), wall_ns=time.time_ns(), **facts)
        )

    class ObservedView(View):
        def pump(self):
            super().pump()
            # Observe only descendants of this exact fixture root; no broad native-home scan.
            try:
                root = psutil.Process(self.pid)
                if root.create_time() != self.birth:
                    return
                children = root.children(recursive=True)
            except psutil.Error:
                return
            for child in children:
                try:
                    if Path(child.exe()).resolve() != client:
                        continue
                    birth = child.create_time()
                    if child.pid not in known:
                        known[child.pid] = birth
                        arguments = child.cmdline()
                        event(
                            "native_child",
                            pid=child.pid,
                            birth=birth,
                            argv_is_plain=len(arguments) == 3
                            and arguments[0] == str(client)
                            and arguments[1] in {"--session-id", "--resume"},
                        )
                    publication = home / "sessions" / (str(child.pid) + ".json")
                    if publication.exists() and not case.report.get("first_native_publication"):
                        raw = publication.read_bytes()
                        record = json.loads(raw)
                        original = case.output / "first-native-publication.json"
                        original.write_bytes(raw)
                        original.chmod(0o600)
                        # Explicit structural/native identity fields only, never arbitrary values.
                        case.report["first_native_publication"] = {
                            "sha256": hashlib.sha256(raw).hexdigest(),
                            "pid": child.pid,
                            "observed_ns": time.monotonic_ns(),
                            "keys": sorted(record),
                            "pid_matches": record.get("pid") == child.pid,
                            "cwd_matches": record.get("cwd") == str(case.target.launch_directory),
                            "has_procStart": "procStart" in record,
                            "has_pidDomain": "pidDomain" in record,
                            "kind_interactive": record.get("kind") == "interactive",
                            "entrypoint_cli": record.get("entrypoint") == "cli",
                        }
                        event("native_publication")
                except (OSError, ValueError, psutil.Error):
                    # Missing/racing observation stays a visibility gap; never repair it.
                    pass
            if case.target.path.exists() and not case.report.get("registration_observed"):
                try:
                    data = read_registration(case.target)
                    case.report["registration_observed"] = data["harness"] == "claude"
                    if case.report["registration_observed"]:
                        event("registration", sid=data["claude"]["session_id"])
                except (OSError, ValueError):
                    pass

    argv = [
        sys.executable,
        "-I",
        "-B",
        "-m",
        "git_harness",
        "run",
        "--target",
        str(case.target.launch_directory),
        "--harness",
        "claude",
    ]
    try:
        event("plain_public_run")
        case.view = ObservedView(argv, dict(os.environ), case.target.launch_directory)
        case.report["native_tuis"] = 1
        case.onboard(ordinary=True)
        event("ordinary_composer_visible")

        def settled_startup():
            if case.report.get("registration_observed"):
                return True
            path = case.target.runtime_directory / "diagnostics.log"
            if path.is_file():
                raw = path.read_bytes()
                marker = b"Claude owned startup did not confirm init"
                if marker in raw:
                    case.report["startup_unconfirmed"] = True
                    case.report["startup_metadata_unknown"] = (
                        b"Claude native metadata cannot be verified" in raw
                    )
                    event("unconfirmed_startup_marker")
                    return True
            return False

        # Wait for actual receipt or the product's existing finite startup refusal.
        # Composer visibility alone would otherwise make early exit cause its own missing receipt.
        case.wait(settled_startup)
        # No model turn is needed to distinguish MCP connection versus registration.
        frame = case.view.screen()
        assert frame and "?forshortcuts" in "".join(frame.split())
        case.action("type-normal-exit", b"/exit")
        case.wait(lambda: "/exit" in case.view.screen())
        case.action("submit-normal-exit", b"\r")
        case.wait(lambda: case.view.status is not None)
        case.report["root_exit"] = case.view.status
        case.report["mcp_failure"] = channel_failure_facts(case.output / "mcp-helper.stderr")
        diagnostic = case.target.runtime_directory / "diagnostics.log"
        if diagnostic.is_file():
            capture = case.output / "plain-owned-diagnostics.log"
            capture.write_bytes(diagnostic.read_bytes())
            capture.chmod(0o600)
        case.report["result"] = "observation-complete"
        case.report["visibility_limits"] = [
            "First publication is the first polling observation, not exact native write time.",
            "Plain root failure is recorded rather than converted into product success.",
            "No Linux result reconstructs the owner's missing Darwin startup predicate.",
        ]
    finally:
        if case.view is not None:
            (case.output / "terminal.bin").write_bytes(case.view.output)
            case.report["forced_fixture_cleanup"] = case.view.close()
        case.report["known_native_dead"] = all(
            process_alive(pid, birth) is False for pid, birth in known.items()
        )
        case.save()
    assert not case.report["forced_fixture_cleanup"] and case.report["known_native_dead"]


if __name__ == "__main__":
    main()
