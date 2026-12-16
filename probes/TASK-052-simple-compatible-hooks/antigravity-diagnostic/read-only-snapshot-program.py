import hashlib,json,sys
from pathlib import Path
sys.path.insert(0,"/workspace/works")
import psutil
from tests.native.antigravity.hook import read_facts
from tests.native.antigravity.oracle import stored_step_facts
from tests.native.antigravity import protocol as wire
from git_harness.session import Target,read_registration,native_session,registered_owner
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ProbeRequest
roots=list(Path("/tmp").glob("gh-agy-native-*/native"))
assert len(roots)==1
root=roots[0];Path("/diagnostic/fixture-root-path").write_text(str(root))
owner=json.loads((root/"owner.json").read_text());native=psutil.Process(owner["pid"])
assert native.create_time()==owner["birth"] and native.cwd()==owner["cwd"]
cwd=Path(owner["cwd"]);target=Target(cwd/".sessions/chosen.json",cwd)
result={"native_live":native.is_running(),"owner_identity_matches":True,"target_present":target.path.exists(),"phase":json.loads(Path("/diagnostic/progress.json").read_text()),"Stop_records":[],"SessionStart_records":0}
for f in (root/"evidence").glob("hook-*.json"):
 value=json.loads(f.read_text())
 if value.get("event")=="SessionStart":result["SessionStart_records"]+=1
 if value.get("event")=="Stop":result["Stop_records"].append({key:value.get(key) for key in ("origin_verified","fully_idle","continuation_active","error_type")})
if target.path.exists():
 try:result["read_facts"]=read_facts(native,cwd)
 except Exception as error:result["read_facts_error_type"]=type(error).__name__
 try:
  data=read_registration(target);session=native_session(target,data);probe=HARNESSES["antigravity"].probe(ProbeRequest(session,1,registration_path=target.path))
  result["probe"]={"available":probe.available,"status":probe.status.value,"safe_queue":probe.safe_queue}
  path=root/"home/.gemini/antigravity-cli/conversations"/(session.session_id+".db")
  result["stored_first_reply_facts"]=stored_step_facts(path,wire.REPLY)
 except Exception as error:result["probe_or_steps_error_type"]=type(error).__name__
result["existing_log_files"]=[{"name":str(f.relative_to(root)),"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in [*root.glob("status.stderr"),*(root/"home/.gemini/antigravity-cli/log").glob("*.log")] if f.is_file() and f.stat().st_size<=2097152]
Path("/diagnostic/snapshot-1.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result))
