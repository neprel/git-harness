"""One-off isolated failing-case replay; adds read-only metadata at _locate failure."""

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
original = json.loads((ROOT / "linux-r1-active-case.json").read_text())["argv"]
argv = list(original)
argv[argv.index("--name") + 1] = "git-harness-task044-codex-diagnostic"
image_index = argv.index("git-harness-task044-latest:r1")
argv = argv[:image_index + 1] + ["run", "--locked", "--offline", "--no-sync", "python", "/tmp/diagnostic-entry.py"]
injection = '''
    import json as _json
    _facts = {"supplied_path": supplied is not None, "sidecar": evidence is not None,
              "home_files": [], "databases": []}
    for _p in sorted(home.rglob("*"))[:300]:
        if not _p.is_symlink() and _p.is_file():
            _facts["home_files"].append({"path": str(_p.relative_to(home)), "size": _p.stat().st_size})
    for _db in sorted(home.glob("*.sqlite")):
        if _db.is_symlink() or not _db.is_file():
            continue
        _row = {"name": _db.name}
        try:
            with closing(sqlite3.connect(_db.as_uri() + "?mode=ro", uri=True)) as _c:
                _c.execute("PRAGMA query_only=ON")
                _row["tables"] = _c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                _row["threads_columns"] = _c.execute("PRAGMA table_info(threads)").fetchall()
                if any(_x[0] == "threads" for _x in _row["tables"]):
                    _row["exact_session"] = _c.execute("SELECT id,rollout_path,cwd FROM threads WHERE id=?", (native.session_id,)).fetchall()
                    _row["thread_count"] = _c.execute("SELECT count(*) FROM threads").fetchone()[0]
        except sqlite3.Error as _e:
            _row["error_type"] = type(_e).__name__
        _facts["databases"].append(_row)
    Path("/tmp/codex-storage-diagnostic.json").write_text(_json.dumps(_facts, indent=2) + "\\n")
'''
entry = '''import runpy, sys
from pathlib import Path
from git_harness.harnesses.codex import storage
p = Path(storage.__file__)
text = p.read_text()
needle = '    raise HistoryConflict("Codex history has no verified path or exact-session index entry")'
assert text.count(needle) == 1
p.write_text(text.replace(needle, INJECTION + needle))
sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "codex", "--suite", "acceptance", "--report", "/tmp/native-diagnostic.json"]
runpy.run_path("scripts/run_native.py", run_name="__main__")
'''.replace("INJECTION", repr(injection))
entry_path = ROOT / "diagnostic-entry.py"
entry_path.write_text(entry)
container = subprocess.check_output(argv, text=True).strip()
try:
    subprocess.run(["docker", "cp", str(entry_path), container + ":/tmp/diagnostic-entry.py"], check=True)
    with (ROOT / "linux-r1-codex-diagnostic.log").open("w") as log:
        result = subprocess.run(["docker", "start", "--attach", container], stdout=log, stderr=subprocess.STDOUT)
    for source, target in [("codex-storage-diagnostic.json", "linux-r1-codex-storage.json"), ("native-diagnostic.json", "linux-r1-codex-diagnostic-report.json")]:
        subprocess.run(["docker", "cp", container + ":/tmp/" + source, str(ROOT / target)], check=True)
    (ROOT / "linux-r1-codex-diagnostic-result.json").write_text(json.dumps({"argv": argv, "container": container, "exit": result.returncode, "instrumentation": "read-only metadata before unchanged HistoryConflict; diagnostic only"}, indent=2) + "\n")
finally:
    subprocess.run(["docker", "rm", "-f", container], check=True, stdout=subprocess.DEVNULL)
