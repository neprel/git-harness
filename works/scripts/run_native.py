"""Explicit repository-only native entry point; no implicit clients or inference.

Run from works/: uv run --locked python scripts/run_native.py --isolation-only
For pinned version gates: --manifest PATH --client NAME (provision first).
Linux uses private namespaces and strace; macOS uses inherited sandbox confinement.
Unavailable confinement means failure before any client starts.
"""

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tests.support.native_isolation import (  # noqa: E402
    FAILURE_REPORT_LIMIT,
    IsolationUnavailable,
    confinement_command,
    enable_loopback,
    verify_isolation,
)
from tests.support.workspace import Processes, Workspace  # noqa: E402


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--isolation-only", action="store_true")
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
    parser.add_argument("--report", type=Path, help="write content-free native test counts")
    args = parser.parse_args(argv)
    if Path.cwd() != ROOT:
        parser.error("run product commands from works/")
    if not args.isolation_only and (args.manifest is None or args.client is None):
        parser.error("native client gates require a provisioned --manifest and --client")
    progress = []
    try:
        if args.inside:
            enable_loopback()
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

            from tests.support.acceptance import acceptance_nodes, integration_nodes

            nodes = (
                acceptance_nodes(args.client)
                if args.suite in {"adapter", "acceptance"}
                else [integration_nodes()[1]]
                if args.suite == "cycle"
                else [str(ROOT / "tests/native/test_pinned_version.py")]
            )

            junit = Path(tempfile.gettempdir()) / "native-junit.xml"
            with tempfile.TemporaryDirectory(prefix="native-tests-") as directory:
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
                        *nodes,
                    ]
                )
                if args.report:
                    from scripts.report_ci import summarize

                    report = summarize(junit)
                    paths = sorted(
                        {path.resolve() for path in Path(directory).glob("*/native-failure.json")}
                    )
                    if len(paths) > 11 or any(
                        path.stat().st_size > FAILURE_REPORT_LIMIT for path in paths
                    ):
                        raise ValueError("native failure summaries exceed the finite case bounds")
                    report["failure_facts"] = [json.loads(path.read_text()) for path in paths]
                    observations = sorted(
                        {
                            path.resolve()
                            for path in Path(directory).glob("*/native-observation.json")
                        }
                    )
                    if len(observations) > 11 or any(
                        path.stat().st_size > 2048 for path in observations
                    ):
                        raise ValueError("native observation summaries exceed finite case bounds")
                    report["observations"] = [json.loads(path.read_text()) for path in observations]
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
                        key: pin[key]
                        for key in ("version", "sha256", "lock_sha256", "pin_sha256")
                        if key in pin
                    }
                    if args.suite == "cycle":
                        report["clients"] = {
                            name: {key: record[key] for key in ("version", "sha256")}
                            for name, record in manifest["clients"].items()
                        }
                    report["node"] = {
                        key: manifest["node"][key]
                        for key in ("version", "sha256", "archive_sha256")
                    }
                    args.report.parent.mkdir(parents=True, exist_ok=True)
                    args.report.write_text(json.dumps(report, indent=2) + "\n")
                return result
        tools = {
            name: path
            for name in ("sandbox-exec", "unshare", "sudo")
            if (path := shutil.which(name))
        }
        arguments = [sys.executable, str(Path(__file__).resolve()), "--inside"]
        arguments += ["--suite", args.suite]
        if args.report:
            arguments += ["--report", str(args.report.resolve())]
        arguments += (
            ["--isolation-only"]
            if args.isolation_only
            else ["--manifest", str(args.manifest.resolve()), "--client", args.client]
        )
        confined = confinement_command(sys.platform, arguments, tools, linux_sudo=args.linux_sudo)
        with tempfile.TemporaryDirectory(prefix="as-native-", dir="/tmp") as temporary:
            workspace = Workspace(Path(temporary))
            # Test dependencies are already installed by locked uv sync. Disable
            # user plugin auto-discovery and all inherited provider variables.
            workspace.environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
            workspace.work = ROOT
            owned = Processes(workspace)
            timeout = 120
            if (
                not args.isolation_only
                and args.client == "codex"
                and args.suite in {"acceptance", "adapter"}
            ):
                from tests.support.acceptance import codex_timing

                timeout = codex_timing()["runner"]
            if (
                not args.isolation_only
                and args.client == "antigravity"
                and args.suite in {"acceptance", "adapter"}
            ):
                from tests.support.acceptance import antigravity_timing

                checkpoint = antigravity_timing(checkpoint_only=True)
                delivery = antigravity_timing(delivery_only=True)
                timeout = checkpoint["capsule"] + delivery["capsule"] + checkpoint["default"]
            if (
                not args.isolation_only
                and args.client == "opencode"
                and args.suite in {"acceptance", "adapter"}
            ):
                from tests.support.acceptance import opencode_timing

                timeout = opencode_timing()["runner"]
            if (
                not args.isolation_only
                and args.client == "pi"
                and args.suite in {"acceptance", "adapter"}
            ):
                from tests.support.acceptance import pi_timing

                timeout = pi_timing()["runner"]
            if (
                not args.isolation_only
                and args.client == "claude"
                and args.suite in {"acceptance", "adapter"}
            ):
                from tests.support.acceptance import claude_timing

                timeout = claude_timing()["runner"]
            if not args.isolation_only and args.suite == "cycle":
                from tests.support.acceptance import cycle_timing

                timeout = cycle_timing()["runner"]
            if sys.platform == "darwin":
                try:
                    result = owned.capture(confined, timeout=timeout)
                except (IsolationUnavailable, OSError, subprocess.TimeoutExpired, ValueError):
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
                out, err = process.communicate(timeout=timeout)
                sys.stdout.write(out.decode(errors="replace"))
                sys.stderr.write(err.decode(errors="replace"))
                return process.returncode
            finally:
                owned.close()
    except (IsolationUnavailable, OSError, subprocess.TimeoutExpired, ValueError) as exc:
        if args.report and sys.platform == "darwin":
            failure = {
                "client": args.client,
                "suite": args.suite,
                "exit": 4,
                "platform": sys.platform,
                "architecture": platform.machine(),
                "error_scope": "inner_entrypoint" if args.inside else "outer_runner",
                "error_type": type(exc).__name__,
            }
            if progress:
                failure["progress"] = {"incomplete": True, "cases": progress}
            if isinstance(exc, subprocess.TimeoutExpired):
                failure["timeout_seconds"] = exc.timeout
            try:
                args.report.parent.mkdir(parents=True, exist_ok=True)
                args.report.write_text(json.dumps(failure, indent=2) + "\n")
            except OSError:
                print("native_runner_report_unavailable", file=sys.stderr)
        print(f"native_isolation_unavailable: {exc}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())
