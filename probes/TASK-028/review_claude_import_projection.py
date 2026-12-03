"""Ordinary imported failure executes actual main; no Native or filesystem metadata reads."""
import contextlib
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0,str(Path.cwd()))
from tests.native.claude import import_controller as imported

events=[]
instances=[]
class Ordinary:
    def __init__(self):
        self.state={}
        self.phase="import"
        self.home=Path("/not-read-by-this-control")
        self.target=SimpleNamespace(launch_directory=Path("/ordinary-private-work"))
        self._failure_native=None
        self._failure_frame={"composer_prompt_form":2,"composer_lower_form":2}
        instances.append(self)
    def run(self):
        events.append("run")
        raise RuntimeError("controlled ordinary imported failure")
    def project_failed_metadata(self):
        events.append("project")
        imported.base.Scenario.project_failed_metadata(self)
    def cleanup(self):
        events.append("cleanup")

with patch.object(imported,"ImportedScenario",Ordinary),contextlib.redirect_stdout(io.StringIO()) as stdout:
    code=imported.main()
actual=json.loads(stdout.getvalue())
assert code==1 and actual["result"]=="failed"
assert events==["run","cleanup"]
assert "failure_observation" not in actual
# The same approved projector would yield zero-read unknowns before cleanup.
instances[0].project_failed_metadata()
projected=instances[0].state["failure_observation"]
assert projected["native_metadata_pid_known"] is False
assert projected["native_metadata_read"] is False
assert projected["composer_prompt_form"]==2
print(json.dumps({"actual_import_main_exit":code,"actual_call_order":["run","cleanup"],
 "required_failure_projector_called":False,"actual_failure_projection_present":False,
 "projector_would_export_zero_reads":projected["native_metadata_read"] is False,
 "projector_would_preserve_cached_frame":True,"Native_invocations":0},indent=2))
