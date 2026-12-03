"""Ordinary Node temp-directory filesystem and actual Core path validation."""
import json
import subprocess
from pathlib import Path

from git_harness.harnesses.pi import protocol, read_context
from git_harness.history import HistoryConflict

script = """
const {mkdtempSync,realpathSync,chmodSync,rmdirSync}=require('node:fs');
const directory=mkdtempSync('/tmp/gh-pi-');chmodSync(directory,0o700);
console.log(JSON.stringify({node:process.versions.node,directory,canonical:realpathSync(directory)}));
process.stdin.once('data',()=>{rmdirSync(directory);process.exit(0)});
"""
child = subprocess.Popen(["node", "-e", script], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True)
try:
    value = json.loads(child.stdout.readline())
    raw = value["directory"] + "/native.sock"
    canonical = value["canonical"] + "/native.sock"
    try:
        read_context.path(raw)
        original_passed = True
    except HistoryConflict:
        original_passed = False
    assert str(read_context.path(canonical)) == canonical
    try:
        read_context.path("relative/native.sock")
        raise AssertionError("nonabsolute endpoint was accepted")
    except HistoryConflict:
        pass
    try:
        protocol._endpoint(Path(canonical))
        raise AssertionError("missing endpoint was accepted")
    except FileNotFoundError:
        pass
    result = {"node":value["node"],"original_mkdtemp_spelling_is_canonical":value["directory"]==value["canonical"],
              "original_endpoint_Core_path_passes":original_passed,
              "realpath_created_directory_endpoint_Core_path_passes":True,
              "created_directory_same_inode":Path(value["directory"]).stat()==Path(value["canonical"]).stat(),
              "directory_mode_0700":Path(value["canonical"]).stat().st_mode&0o777==0o700,
              "nonabsolute_Core_path_refused":True, "missing_endpoint_refused":True,
              "native_client_invocations":0,"qualification":"ordinary local Node filesystem; actual Intel endpoint spelling not exported"}
finally:
    child.communicate("quit\n", timeout=5)
    assert child.returncode == 0
result['normal_cleanup_removed_directory'] = not Path(value['canonical']).exists()
print(json.dumps(result,indent=2))
