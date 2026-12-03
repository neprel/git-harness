"""Release requirements map to actual native tests; version gates cannot substitute."""

import json
from pathlib import Path

from git_harness.defaults import DEFAULTS
from git_harness.validation import duration

CLIENTS = ("codex", "claude", "opencode", "pi", "antigravity")
CASES = (
    "discovery",
    "configuration",
    "startup",
    "shutdown",
    "registration",
    "native_delivery",
    "idle_wake",
    "busy_queue",
    "check",
    "run_resume",
    "safe_cleanup",
    "nested_layout",
)
ROOT = Path(__file__).resolve().parents[2]


def antigravity_timing(*, checkpoint_only=False, delivery_only=False):
    """Finite fixture allowances; public defaults and functional quotas stay fixed."""
    if checkpoint_only and delivery_only:
        raise ValueError("choose one Antigravity case")
    positive = duration(DEFAULTS.timeout)
    actors = 1 if delivery_only else 2
    main = 4 if checkpoint_only else 5 if delivery_only else 6
    # Setup reserve includes config/prime and each owned launch. CLI wrappers
    # also cover startup for stop/sync; MAIN waits are not transport admission.
    cli = 5 if checkpoint_only else 8 if delivery_only else 10
    reads = 4 if checkpoint_only else 3 if delivery_only else 5
    worker_sends = 0 if checkpoint_only else 2
    timer_wait = 0 if checkpoint_only else 8
    local_import = 0 if checkpoint_only or delivery_only else 13  # writer3 + sync5 + reuse5
    controller = (
        actors * 45
        + cli * (positive + 5)
        + (main + worker_sends + reads + actors) * positive
        + timer_wait
        + local_import
    )
    return {
        "default": positive,
        "command": positive + 5,
        "controller": controller,
        "capsule": controller + positive,
    }


def opencode_timing():
    """Existing four controller allowances and one aggregate startup reserve."""
    controller = 100
    return {
        "controller": controller,
        "runner": len(acceptance_nodes("opencode")) * controller + duration(DEFAULTS.timeout),
    }


def pi_timing():
    """One finite Pi fixed-path allowance; public defaults/negative gates stay fixed."""
    positive = duration(DEFAULTS.timeout)
    command = positive + 5
    # Two owned setup/local-work reserves include two startup20 windows.
    # Twelve CLI wrappers; seven other20 windows; five probe tails + busy probe.
    # Three echo5, two exit10, wrong-owner5 and timer-death3 remain unchanged.
    controller = 2 * 45 + 12 * command + 7 * 20 + 6 * positive + 3 * 5 + 2 * 10 + 5 + 3
    capsule = controller + 25  # Existing cleanup15 plus residual10 margin.
    return {
        "default": positive,
        "command": command,
        "controller": controller,
        "capsule": capsule,
        "runner": capsule + positive,
        # Seed can still be finishing once the provider starts its hold.
        # This overlaps the counted controller work; never add it again.
        "provider_hold": command + 20 + positive + command,
    }


def codex_timing():
    """One existing four-view path; finite source ledger, not a native SLA."""
    positive = duration(DEFAULTS.timeout)
    stop = duration(DEFAULTS.stop_timeout)
    command, startup, wait = positive + 5, 45, 20
    close = 3 * stop + positive + 5
    controller = (
        4 * (startup + 2 * positive)
        + 11 * command
        + 4 * (wait + 3 * positive)
        + wait
        + positive
        + 3 * positive
        + positive
        + positive
        + stop
        + positive
        + stop
        + 4
        + 5
        + 4 * close
        + 25
    )
    capsule = controller + 8
    return {
        "default": positive,
        "command": command,
        "startup": startup,
        "wait": wait,
        "close": close,
        "controller": controller,
        "capsule": capsule,
        "runner": capsule + command + 17,  # Public config runs outside the controller.
        "provider_hold": command + wait + positive + command + 4,
    }


def claude_timing(case="ordinary"):
    """The existing three Claude paths; source allowances, not a native SLA."""
    positive = duration(DEFAULTS.timeout)
    command, startup, wait = positive + 5, 45, 20
    close = 2 * duration(DEFAULTS.stop_timeout) + positive + 5
    ordinary = (
        2 * (startup + positive)
        + 4 * command
        + 3 * 8
        + 4 * (wait + positive)
        + 3 * wait
        + positive
        + 5
        + 2 * close
        + 1  # Existing timer-death0.8 rounded up; the actual check stays0.8.
        + 25
    )
    imported = startup + positive + 5 * command + 45 + 2 * (wait + positive)
    imported += 2 * positive + wait + close + 25
    channels = 45 + 8 * 18 + 20 + 25 + 15 + 5 + 15 + 25
    capsules = {"ordinary": ordinary + 5 + 13, "imported": imported + 5 + 13}
    capsules["channels"] = channels + 20
    controllers = {"ordinary": ordinary, "imported": imported, "channels": channels}
    holds = {
        "ordinary": command + wait + positive + 8,
        "imported": command,
        "channels": 18 + 20 + 18 + 18 + 18 + 5,
    }
    if case not in controllers:
        raise ValueError("choose one existing Claude case")
    return {
        "default": positive,
        "command": 18 if case == "channels" else command,
        "startup": startup,
        "wait": wait,
        "close": close,
        "controller": controllers[case],
        "capsule": capsules[case],
        "provider_hold": holds[case],
        # Existing TLS3x15, three teardown10, local25 and pytest startup15.
        "runner": sum(capsules.values()) + 45 + 3 * 10 + 25 + 15,
    }


def cycle_timing():
    """One six-view path; approved fixture allowances, not a native SLA."""
    positive = duration(DEFAULTS.timeout)
    command, startup, wait = positive + 5, 45, 20
    close = 3 * duration(DEFAULTS.stop_timeout) + positive + 5
    controller = (
        3 * positive  # Initial codec write/read/canonical writer.
        + 6 * (startup + positive)
        + 2 * wait  # Claude/Agy empty MAIN input.
        + 5 * 5  # MAIN echo.
        + 6 * (wait + 2 * positive)
        + 12 * command
        + wait  # Claude empty slash-close input.
        + 5 * 5  # Slash-close echo.
        + 2 * wait  # Agy empty input and second Ctrl-D confirmation.
        + 6 * close
        + 6 * 2  # Existing renderer close.
        + command  # Selected OpenCode service stop.
        + 25  # Local snapshots/exports/bookkeeping.
    )
    capsule = controller + 15 + 25 + 5 + 10 + 10
    return {
        "default": positive,
        "command": command,
        "startup": startup,
        "wait": wait,
        "close": close,
        "controller": controller,
        "capsule": capsule,
        "runner": capsule + 15 + 15 + 30 + 25 + 15 + 15,
    }


def acceptance_nodes(client: str, *, root: Path = ROOT) -> list[str]:
    value = json.loads((root / "tests/native/acceptance.json").read_text())
    if value.get("schema_version") != 1 or client not in CLIENTS:
        raise ValueError("unsupported native acceptance manifest/client")
    entry = value.get("clients", {}).get(client, {})
    missing = [case for case in CASES if not entry.get("cases", {}).get(case)]
    if missing:
        raise ValueError(f"native acceptance incomplete for {client}: {', '.join(missing)}")
    nodes = [entry["cases"][case] for case in CASES]
    for node in nodes:
        filename, separator, test = node.partition("::")
        path = root / filename
        if (
            not separator
            or not test.startswith("test_")
            or not filename.startswith("tests/native/")
            or not path.resolve().is_relative_to((root / "tests/native").resolve())
            or path.name == "test_pinned_version.py"
            or not path.is_file()
        ):
            raise ValueError("acceptance must identify an existing native test, not a version gate")
    # A shared cycle proves nested receiving/registration for Claude. Dispatch it
    # only in the one global cycle job, never once again as a per-client case.
    shared = value.get("integration", {}).get("native_cycle")
    if shared in nodes:
        integration_nodes(root=root)
    return list(dict.fromkeys(node for node in nodes if node != shared))


def integration_nodes(*, root: Path = ROOT) -> list[str]:
    """Shared integration evidence, independent of every client's lifecycle cases.

    The synthetic cohort runs in default pytest. Run the shared Native cycle once
    with all five provisioned clients, not once per adapter job. This map checks
    executable references; it never turns a reference into execution evidence.
    """
    value = json.loads((root / "tests/native/acceptance.json").read_text())
    nodes = []
    for case, group in (("synthetic_routes", "integration"), ("native_cycle", "native")):
        node = value.get("integration", {}).get(case, "")
        filename, separator, test = node.partition("::")
        path = root / filename
        if (
            value.get("schema_version") != 1
            or not separator
            or not test.startswith("test_")
            or not filename.startswith(f"tests/{group}/")
            or not path.resolve().is_relative_to((root / f"tests/{group}").resolve())
            or path.name == "test_pinned_version.py"
            or not path.is_file()
        ):
            raise ValueError(f"integration acceptance incomplete: {case}")
        nodes.append(node)
    return nodes
