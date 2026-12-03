"""Ordinary known-file grammar projection, not a Native metadata observation."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0,str(Path.cwd()))
from tests.native.claude.failure_projection import metadata_facts
from git_harness.harnesses.claude import metadata

def forbidden(*args,**kwargs):
    raise AssertionError("no Native/process query in this control")

results=[]
with tempfile.TemporaryDirectory(prefix="review-start-shape-",dir="/tmp") as d:
    home=Path(d)
    (home/"sessions").mkdir()
    file=home/"sessions/91.json"
    record={"pid":91,"sessionId":"ordinary-fixture","cwd":str(home),
            "version":metadata.VERSION,"kind":"interactive","entrypoint":"cli",
            "status":"idle","pidDomain":"darwin"}
    with patch.object(metadata,"observe",forbidden),patch.object(metadata,"_process",forbidden),patch.object(subprocess,"Popen",forbidden):
        for name,extra in [("absent",{}),("null",{"procStart":None}),
                           ("invalid",{"procStart":"unknown"}),
                           ("valid",{"procStart":"Thu Dec  3 12:00:00 2026"})]:
            file.write_text(json.dumps({**record,**extra}))
            facts=metadata_facts(home,91,"ordinary-fixture",home)
            assert facts["native_metadata_error_group"] is None
            results.append({"ordinary_procStart_case":name,
                            "types_ok":facts["native_metadata_types_ok"],
                            "grammar":facts["native_metadata_start_grammar"]})
assert [(x["types_ok"],x["grammar"]) for x in results]==[(False,None),(False,False),(True,False),(True,True)]
print(json.dumps({"ordinary_controls":results,"Native_invocations":0},indent=2))
