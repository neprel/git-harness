"""One authorized zero-turn producer reference; not a product entry point."""

import hashlib
import json
import os
import sqlite3
import stat
import sys
import tempfile
from contextlib import closing
from pathlib import Path


def read_schema(path):
    """Selected ended Native database only; no rows, aliases or partial files."""
    path = Path(path)
    if path.resolve() != path or path.is_symlink():
        raise ValueError("summary path is not canonical")
    before = path.stat()
    if not stat.S_ISREG(before.st_mode) or before.st_uid != os.geteuid():
        raise ValueError("summary is not an owned regular file")
    if not 0 < before.st_size <= 2 * 1024**2:
        raise ValueError("summary exceeds bound")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        columns = db.execute("PRAGMA table_info(conversation_summaries)").fetchall()
    after = path.stat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
        after.st_dev,
        after.st_ino,
        after.st_size,
        after.st_mtime_ns,
    ):
        raise ValueError("summary changed")
    if not columns or len(columns) > 128:
        raise ValueError("summary schema unavailable")
    encoded = json.dumps(columns, separators=(",", ":")).encode()
    if len(encoded) > 65536:
        raise ValueError("schema vector exceeds bound")
    return columns, {"bytes": before.st_size, "schema_sha256": hashlib.sha256(encoded).hexdigest()}


def observe(case, prepare, manifest, server, output, schema):
    source = case.workspace
    receiving = prepare(
        source.root.with_name(source.root.name + "-receiving"), manifest, server.url
    )
    for workspace in (source, receiving):
        path = workspace.work / ".claude/settings.json"
        settings = json.loads(path.read_text())
        settings["disabledMcpjsonServers"] = ["git-harness", "git-harness-tools"]
        path.write_text(json.dumps(settings))
    case.select_workspace(receiving)
    case.initialize_antigravity()
    setup = case.report["antigravity_initialization"]
    if (
        setup["stage"] != "closed"
        or type(setup["foreground_exit"]) is not int
        or setup["foreground_exit"] != 0
        or setup["owner_gone"] is not True
        or setup["registration_present"] is not False
        or case.server.requests
        or case.server.discoveries
        or case.store.index_path.exists()
        or case.target.path.exists()
    ):
        raise ValueError("initializer did not establish ended zero-turn source")
    actual, facts = read_schema(
        Path(case.env["HOME"]) / ".gemini/antigravity-cli/conversation_summaries.db"
    )
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE conversation_summaries (" + schema + ")")
        expected = db.execute("PRAGMA table_info(conversation_summaries)").fetchall()
    value = {
        "scope": "new native-owned initialized schema, not original failed database",
        "version": manifest["clients"]["antigravity"]["version"],
        "initialization": setup,
        "actual": actual,
        "expected": expected,
        "equal": actual == expected,
        **facts,
    }
    fd = os.open(output / "schema.private.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as stream:
        json.dump(value, stream)


def child(root, output, manifest_path):
    from git_harness.harnesses.antigravity.selection import SUMMARY_SCHEMA
    from tests.native.cycle_controller import Cycle, export_diagnostics, prepare, provider
    from tests.support.native_isolation import verify_isolation

    verify_isolation()
    manifest = json.loads(Path(manifest_path).read_text())
    with provider() as server:
        case = Cycle(Path(root), Path(output), manifest, server)
        try:
            observe(case, prepare, manifest, server, Path(output), SUMMARY_SCHEMA)
        finally:
            if case.view is not None:
                case.view.close()
            export_diagnostics(case, Path(output))


def parent(manifest_path, output):
    from tests.support.native_isolation import enable_loopback, run_audited_client, verify_isolation
    from tests.support.provisioning import verify_client, verify_node

    enable_loopback()
    verify_isolation()
    manifest = json.loads(Path(manifest_path).read_text())
    for record in manifest["clients"].values():
        verify_client(record)
    verify_node(manifest["node"], sys.platform, __import__("platform").machine())
    output = Path(output)
    output.mkdir(mode=0o700)
    source = Path("/workspace/works")
    script = Path(__file__).resolve()
    bootstrap = (
        "import sys,runpy;sys.path.insert(0,sys.argv[1]);"
        "m=runpy.run_path(sys.argv[2]);m['child'](*sys.argv[3:])"
    )
    with tempfile.TemporaryDirectory(prefix="gh-cycle-", dir="/tmp") as temporary:
        root = Path(temporary)
        result = run_audited_client(
            [
                sys.executable,
                "-I",
                "-B",
                "-c",
                bootstrap,
                str(source),
                str(script),
                str(root / "native"),
                str(output),
                str(manifest_path),
            ],
            environment={
                "HOME": str(root),
                "TMPDIR": str(root),
                "PATH": f"{Path(sys.executable).parent}:/usr/bin:/bin",
            },
            cwd=root,
            timeout=900,
        )
        (output / "audit.private.json").write_text(json.dumps({"exit": result.returncode}))
        return result.returncode


if __name__ == "__main__":
    sys.path.insert(0, "/workspace/works")
    raise SystemExit(parent(Path(sys.argv[1]), Path(sys.argv[2])))
