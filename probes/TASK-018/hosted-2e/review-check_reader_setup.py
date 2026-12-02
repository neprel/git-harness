"""Offline exact probe bytes, bootstrap/collection, cleanup AST; Native zero."""
import ast
import json
import subprocess
from pathlib import Path

probe = Path.cwd().parent / "probes/TASK-018/hosted-2e"
record = json.loads((probe / "reader-image.json").read_text())
tree = ast.parse((probe / "run_reader.py").read_text())
program = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "program" for t in n.targets))
compile(program, "reader-inner", "exec")
def cleanup(source):
    tree = ast.parse(source)
    loop = next(n for n in tree.body if isinstance(n, ast.For))
    block = next(n for n in loop.body if isinstance(n, ast.Try))
    return ast.dump(ast.Module(body=block.finalbody, type_ignores=[]))
assert cleanup((probe / "run_reader.py").read_text()) == cleanup((probe / "run_owned_decline.py").read_text().replace("owned-decline", "reader"))
program = '''import hashlib,json,subprocess,sys
from pathlib import Path
record=RECORD
for name,sha in record['probe_sha256'].items():
 path=Path('/opt/reader')/name
 assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
 compile(path.read_text(),name,'exec')
assert Path('/opt/reader/reader-strace').stat().st_mode & 0o111
command=[sys.executable,'-c',"import sys;sys.path.insert(0,'/opt/reader');import pytest;raise SystemExit(pytest.main(sys.argv[1:]))",'-p','reader_plugin','-o','addopts=','-m','native','--collect-only','-q','--native-manifest','/opt/task018/native/manifest.json','--native-client','claude','tests/native/test_claude.py::test_owned_core_ordinary']
result=subprocess.run(command,capture_output=True,text=True,timeout=20)
assert result.returncode==0,result.stderr
assert '1 test collected' in result.stdout,result.stdout
print(json.dumps({'native_invocations':0,'exact_probe_files':len(record['probe_sha256']),'ordinary_nodes_collected':1,'bootstrap_loaded':True}))
'''.replace("RECORD", repr(record))
container = subprocess.check_output(["docker", "create", "--network", "none", "--cap-drop", "ALL", "--entrypoint", "/workspace/works/.venv/bin/python", "--workdir", "/workspace/works", record["image"], "-I", "-B", "-c", program], text=True).strip()
try:
    result = subprocess.run(["docker", "start", "--attach", container], capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    facts = json.loads(result.stdout)
finally:
    subprocess.run(["docker", "rm", "--force", container], capture_output=True, check=True)
    absent = subprocess.run(["docker", "inspect", container], capture_output=True, text=True)
    assert absent.returncode == 1 and "no such object" in absent.stderr.lower()
facts.update(container_absence_verified=True, original_driver_cleanup_ast_unchanged=True)
Path("/tmp/review-reader-setup.json").write_text(json.dumps(facts, indent=2) + "\n")
print(json.dumps(facts))
