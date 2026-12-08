import runpy, sys
from pathlib import Path
from git_harness.harnesses.codex import storage
p = Path(storage.__file__)
text = p.read_text()
needle = '    raise HistoryConflict("Codex history has no verified path or exact-session index entry")'
assert text.count(needle) == 1
p.write_text(text.replace(needle, '\n    import json as _json\n    _facts = {"supplied_path": supplied is not None, "sidecar": evidence is not None,\n              "home_files": [], "databases": []}\n    for _p in sorted(home.rglob("*"))[:300]:\n        if not _p.is_symlink() and _p.is_file():\n            _facts["home_files"].append({"path": str(_p.relative_to(home)), "size": _p.stat().st_size})\n    for _db in sorted(home.glob("*.sqlite")):\n        if _db.is_symlink() or not _db.is_file():\n            continue\n        _row = {"name": _db.name}\n        try:\n            with closing(sqlite3.connect(_db.as_uri() + "?mode=ro", uri=True)) as _c:\n                _c.execute("PRAGMA query_only=ON")\n                _row["tables"] = _c.execute("SELECT name FROM sqlite_master WHERE type=\'table\'").fetchall()\n                _row["threads_columns"] = _c.execute("PRAGMA table_info(threads)").fetchall()\n                if any(_x[0] == "threads" for _x in _row["tables"]):\n                    _row["exact_session"] = _c.execute("SELECT id,rollout_path,cwd FROM threads WHERE id=?", (native.session_id,)).fetchall()\n                    _row["thread_count"] = _c.execute("SELECT count(*) FROM threads").fetchone()[0]\n        except sqlite3.Error as _e:\n            _row["error_type"] = type(_e).__name__\n        _facts["databases"].append(_row)\n    Path("/tmp/codex-storage-diagnostic.json").write_text(_json.dumps(_facts, indent=2) + "\\n")\n' + needle))
sys.argv = ["scripts/run_native.py", "--inside", "--manifest", "/opt/native/manifest.json", "--client", "codex", "--suite", "acceptance", "--report", "/tmp/native-diagnostic.json"]
runpy.run_path("scripts/run_native.py", run_name="__main__")
