"""Derive a no-client/no-inference full bootstrap check from the exact native capsule."""
import hashlib,json
from pathlib import Path
root=Path.cwd().parent;folder=root/'probes/TASK-013/history-context'
base=(root/'probes/TASK-013/native-history-context.py').read_text()
version=" version=invoke('version',[client,'--version']);assert version.returncode==0 and version.stdout.strip() in {b'2.0.23',b'opencode v2.0.23'}"
assert version in base
script=base.replace(version," report['native_client_invocations']=0;report['bootstrap_smoke_only']=True")
marker='"""One pinned real-TUI/Core registration lifecycle test; zero inference."""'
assert marker in script
files={
 '/tmp/startup-smoke.py':folder/'startup-smoke.py',
 '/tmp/raw-counter-check.py':folder/'raw-counter-check.py',
 '/workspace/probes/TASK-013/history-context/generate.py':folder/'generate.py',
}
extra=''
for target,path in files.items():
 extra+='Path('+repr(target)+').parent.mkdir(parents=True,exist_ok=True)\n'
 extra+='Path('+repr(target)+').write_text('+repr(path.read_text())+')\n'
script=script.replace(marker,extra+marker,1)
start=script.index("  result=invoke('native-history-context'")
end=script.index(" report['result']='passed'",start)
script=script[:start]+'''  raw=invoke('raw-counter-smoke',['/usr/local/bin/python','-I','/tmp/raw-counter-check.py','/workspace/probes/TASK-013/history-context'],timeout=20)
  assert raw.returncode==0
  report['raw_counter']=json.loads(Path('/workspace/probes/TASK-013/history-context/raw-counter-check.json').read_text())
  result=invoke('installed-startup-smoke',[str(installed/'bin/python'),'-I','/tmp/startup-smoke.py'],timeout=20)
  assert result.returncode==0,(result.stdout,result.stderr)
  report['startup']=json.loads(result.stdout)
  report['provider_requests']=len(provider.requests);provider.assert_clean();assert not provider.requests
  assert report['startup']['native_client_invocations']==0
'''+script[end:]
script=script.replace("'installed_history_context':True", "'installed_history_context':False")
compile(script,'bootstrap-smoke-capsule','exec')
destination=root/'probes/TASK-013/bootstrap-history-context.py';destination.write_text(script)
metadata={'source_revision':'190ef283602cf012461030d4b545819bd6073aed','base_capsule_sha256':hashlib.sha256(base.encode()).hexdigest(),'smoke_capsule_sha256':hashlib.sha256(script.encode()).hexdigest(),'native_client_invocations':0,'provider_requests':0,'file_hashes':{target:hashlib.sha256(path.read_bytes()).hexdigest() for target,path in files.items()}}
(folder/'bootstrap-snapshot.json').write_text(json.dumps(metadata,indent=2)+'\n')
print(json.dumps(metadata))
