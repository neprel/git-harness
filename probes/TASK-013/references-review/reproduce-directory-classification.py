"""Existing directory inputs must use bounded existing regular-file precedence."""
import json,tempfile
from pathlib import Path
from git_harness.defaults import Environment
from git_harness.session import resolve_target,read_registration
with tempfile.TemporaryDirectory(prefix="reference-dir-") as d:
 for directory,filename in [("project.json","agent.json"),("1","1")]:
  root=Path(d)/directory
  expected=root/".harness"/filename;expected.parent.mkdir(parents=True)
  expected.write_text(json.dumps({"agent_id":"fixture","harness":"fake","fake":{"session_id":"A"}}))
  env=Environment.from_environ({"GIT_HARNESS_FILE":filename})
  row={"existing_directory":directory,"configured_file":filename,"expected_regular_file":str(expected)}
  for create in (False,True):
   try:
    target=resolve_target(str(root),Path(d),env,create=create)
    row[str(create)]={"resolved":str(target.path),"selected_existing_regular_file":target.path.is_file()}
    try:read_registration(target)
    except Exception as e:row[str(create)]["read_error"]=str(e)
   except Exception as e:row[str(create)]={"error":str(e)}
  print(json.dumps(row))
