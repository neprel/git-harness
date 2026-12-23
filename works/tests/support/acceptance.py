"""Release requirements map to actual native tests; version gates cannot substitute."""

import json
from pathlib import Path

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
    "mcp_tools",
)
ROOT = Path(__file__).resolve().parents[2]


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
    for case, group in (
        ("synthetic_routes", "integration"),
        ("native_cycle", "native"),
        ("native_mcp_tmux", "native"),
        ("mcp_owned_windows", "integration"),
    ):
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
