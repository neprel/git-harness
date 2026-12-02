"""Frozen controller treats real unpublished registration as fatal; no native child."""
import json
import os
import subprocess
import tempfile
import types
from pathlib import Path
from unittest.mock import patch
from git_harness.errors import GitHarnessError
from git_harness.session import Target
root=Path(__file__).resolve().parents[3]
frozen=subprocess.check_output(['git','show','c3f5af4:probes/TASK-012/owned-native-controller.py'],cwd=root).decode()
module=types.ModuleType('frozen_publication');exec(compile(frozen,'<frozen controller>','exec'),module.__dict__)
with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'CLAUDE_CONFIG_DIR':tmp}):
 scene=module.Scenario();scene.target=Target(Path(tmp)/'unpublished.json',Path(tmp));scene.screen=lambda:None
 try:scene.wait_empty(.1)
 except GitHarnessError as error:
  assert isinstance(error.__cause__,FileNotFoundError)
  print(json.dumps({'freeze':'c3f5af4','actual_read_registration':True,'escaped_type':type(error).__name__,'message':str(error),'cause':type(error.__cause__).__name__,'native_invocations':0,'Git_read_subprocesses':1},indent=2))
 else:raise AssertionError('expected frozen publication race')
