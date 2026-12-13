"""Read-only retention of an already-triggered manual Release build."""
from pathlib import Path
import subprocess,json,hashlib,zipfile,io
p=Path(__file__).resolve().parent
prefix="repos/neprel/git-harness/actions/runs/49075903252"
def api(x):return subprocess.check_output(["gh","api",x])
def save(n,v):(p/n).write_text(json.dumps(v,indent=2)+"\n")
def extract(raw,dest):
 z=zipfile.ZipFile(io.BytesIO(raw))
 for n in z.namelist():assert not Path(n).is_absolute() and ".." not in Path(n).parts
 z.extractall(dest)
 return z.namelist()
r=json.loads(api(prefix));assert r["status"]=="completed" and r["head_sha"]=="17ad76368c5a0460e7fd9a6dab6a4101214813c1" and r["event"]=="workflow_dispatch" and r["run_attempt"]==1
save("final-run.json",r)
j=json.loads(api(prefix+"/attempts/1/jobs?per_page=100"));save("final-jobs.json",j)
a=json.loads(api(prefix+"/artifacts?per_page=100"));save("final-artifacts.json",a)
raw=api(prefix+"/attempts/1/logs");(p/"official-logs.zip").write_bytes(raw);extract(raw,p/"official-logs")
records=[]
for x in a["artifacts"]:
 raw=api(f"repos/neprel/git-harness/actions/artifacts/{x['id']}/zip");dest=p/"original-artifacts";dest.mkdir(exist_ok=True);(dest/(x["name"]+".zip")).write_bytes(raw)
 records.append({"name":x["name"],"id":x["id"],"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"files":extract(raw,p/"artifacts"/x["name"])})
save("artifact-downloads.json",records)
save("final-annotations.json",[{"name":x["name"],"annotations":json.loads(api(f"repos/neprel/git-harness/check-runs/{x['id']}/annotations"))} for x in j["jobs"]])
print("Original Release evidence retained",r["conclusion"],[(x["name"],x["conclusion"]) for x in j["jobs"]])
