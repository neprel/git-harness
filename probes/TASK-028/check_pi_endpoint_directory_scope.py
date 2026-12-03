"""Exact one-expression correction; no Native invocation."""
import hashlib
import json
import subprocess
from pathlib import Path

root=Path(__file__).resolve().parents[2]
base='cc487950'
path='works/src/git_harness/harnesses/pi/extension.ts'
old=subprocess.check_output(['git','show',base+':'+path],cwd=root).decode()
now=(root/path).read_text()
original='const directory = mkdtempSync("/tmp/gh-pi-"); chmodSync(directory, 0o700)'
corrected='const directory = realpathSync(mkdtempSync("/tmp/gh-pi-")); chmodSync(directory, 0o700)'
assert old.count(original)==1 and now.count(corrected)==1
assert now.replace(corrected,original)==old
changed=subprocess.check_output(['git','diff','--name-only',base,'--','works/src','works/scripts','.github/workflows','works/tests'],cwd=root).decode().splitlines()
assert changed==[path],changed
print(json.dumps({'result':'passed','base':base,'one_expression_only':True,
                  'whole_extension_bytes_restored':True,'extension_sha256':hashlib.sha256(now.encode()).hexdigest(),
                  'same_owned_creation_prefix_and_directory_mode':True,
                  'same_scope_endpoint_listen_peer_inode_cleanup_guards':True,
                  'all_other_product_tests_runner_workflow_budgets_unchanged':True,
                  'native_client_invocations':0},indent=2))
