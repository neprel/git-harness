"""Exact runner environment seam + ordinary pytest through owned confinement."""

import ast
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
from tests.support.native_isolation import confinement_command
from tests.support.workspace import Processes, Workspace

ROOT = Path.cwd()
tree = ast.parse((ROOT / "scripts/run_native.py").read_text())
selection = next(node for node in ast.walk(tree) if isinstance(node, ast.If)
                 and "os.environ.get('PYTEST_ADDOPTS')" in ast.unparse(node.test))
literal = '-k "test_owned_core_ordinary"'
workflow = json.loads((ROOT.parent / ".github/workflows/_native-acceptance.yml").read_text())
step = next(item for item in workflow["jobs"]["macos-claude"]["steps"] if "Run the existing Claude" in item.get("name", ""))
assert step["env"] == {"PYTEST_ADDOPTS":literal}
code = '''import json,sys,pytest
class Capture:
 def __init__(self):self.passed=[];self.deselected=[]
 def pytest_runtest_logreport(self,report):
  if report.when=='call' and report.passed:self.passed.append(report.nodeid.split('::')[-1])
 def pytest_deselected(self,items):self.deselected.extend(item.name for item in items)
p=Capture();result=pytest.main(['-o','addopts=','-m','native','--strict-markers','-q','-c',sys.argv[1],sys.argv[2]],plugins=[p])
print(json.dumps({'exit':int(result),'passed':p.passed,'deselected':p.deselected}))
raise SystemExit(result)
'''
cases = [("default","darwin","claude","acceptance",None,3),
         ("ordinary-only","darwin","claude","acceptance",literal,1),
         ("unreviewed","darwin","claude","acceptance","-k test_owned_core_ordinary",3),
         ("Linux-unchanged","linux","claude","acceptance",literal,3),
         ("other-client","darwin","pi","acceptance",literal,3),
         ("cycle-unchanged","darwin","claude","cycle",literal,3)]
rows = []
assert sys.platform == "darwin" and shutil.which("sandbox-exec")
with tempfile.TemporaryDirectory(prefix="gh-ordinary-only-", dir="/tmp") as temporary:
    for index,(name,platform,client,suite,value,count) in enumerate(cases):
        workspace = Workspace(Path(temporary) / str(index))
        workspace.environment["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
        assert "PYTEST_ADDOPTS" not in workspace.environment
        with patch.dict(os.environ,{} if value is None else {"PYTEST_ADDOPTS":value},clear=True):
            namespace={"sys":SimpleNamespace(platform=platform),"args":SimpleNamespace(client=client,suite=suite,isolation_only=False),"os":os,"workspace":workspace}
            exec(compile(ast.Module(body=[selection],type_ignores=[]),"<exact-runner-selection>","exec"),namespace)
        config = workspace.work / "pytest.ini"
        config.write_text("[pytest]\nmarkers = native: ordinary test selector counter\n")
        test = workspace.work / "test_cases.py"
        test.write_text("import pytest\npytestmark=pytest.mark.native\ndef test_owned_core_ordinary(): pass\ndef test_channels_existing_tui(): pass\ndef test_imported_core_context(): pass\n")
        command=[sys.executable,"-I","-B","-c",code,str(config),str(test)]
        confined=confinement_command("darwin",command,{"sandbox-exec":shutil.which("sandbox-exec")})
        owned = Processes(workspace)
        try:
            process = owned.spawn(confined,text=True)
            stdout,stderr = process.communicate(timeout=15)
            assert process.returncode == 0,stderr
            result=json.loads(stdout.splitlines()[-1])
            assert len(result["passed"])==count and len(result["deselected"])==3-count
            assert count==3 or result["deselected"]==["test_channels_existing_tui","test_imported_core_context"]
            rows.append({"case":name,"selected_passed":len(result["passed"]),"deselected":len(result["deselected"]),"forwarded_exact_env":workspace.environment.get("PYTEST_ADDOPTS")==literal,"actual_Workspace_Processes_confinement_pytest":True})
        finally: owned.close()
print(json.dumps({"observations":rows,"native_invocations":0,"existing_default_nodes_and_Linux_cycle_preserved":True},indent=2))
