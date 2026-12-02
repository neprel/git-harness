"""Setup only: add unchanged locked OpenCode to verified prerequisite image; no execution."""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
root=Path.cwd().parent;evidence=root/'probes/TASK-013'
parser=argparse.ArgumentParser();parser.add_argument('--revision',required=True);args=parser.parse_args()
commands=[];container=None
base='sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb'
report={'native_client_invocations':0,'base_image':base}
def run(argv,timeout=60):
 r=subprocess.run(argv,capture_output=True,text=True,timeout=timeout);commands.append({'argv':argv,'exit':r.returncode,'stderr':r.stderr})
 if r.returncode:raise RuntimeError(r.stderr+r.stdout)
 return r.stdout.strip()
setup="""import json,sys,struct,platform
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.provisioning import install_client,sha256,NODE_VERSION
path=Path('/opt/native/manifest.json');manifest=json.loads(path.read_text());node=Path(manifest['node']['directory'])
assert manifest['node']['version']==NODE_VERSION=='22.19.0'
assert sha256(node/'bin/node')==manifest['node']['sha256']
manifest['clients']['opencode']=install_client(node,Path('/opt/native/opencode'),'opencode',Path('/workspace/works/tests/native/locks'),architecture='aarch64')
exe=Path(manifest['clients']['opencode']['executable'])
assert sha256(exe)=='371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671'
with exe.open('rb') as stream:header=stream.read(64)
assert header[:6]==b'\\x7fELF\\x02\\x01' and struct.unpack('<H',header[18:20])[0]==183
manifest['clients']['opencode']['elf_machine']=183
manifest['clients']['opencode']['elf_class']=64
manifest['clients']['opencode']['platform']=sys.platform
manifest['clients']['opencode']['architecture']=platform.machine()
assert platform.machine()=='aarch64'
path.write_text(json.dumps(manifest,indent=2)+'\\n')
print(json.dumps(manifest,indent=2))
"""
try:
 report['source']=run(['git','-C',str(root),'rev-parse',args.revision])
 with tempfile.TemporaryDirectory(prefix='task013-provision-') as tmp:
  archive=Path(tmp)/'works.tar';run(['git','-C',str(root),'archive','-o',str(archive),report['source'],'works']);report['source_archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  container=run(['docker','create','--platform','linux/arm64','--init','--cpus','2','--memory','2g','--pids-limit','256','--cap-drop','ALL','--cap-add','SYS_PTRACE','--security-opt','no-new-privileges','--workdir','/workspace/works','--entrypoint','/bin/sh',base,'-c','exec sleep infinity'])
  run(['docker','start',container]);run(['docker','cp',str(archive),container+':/tmp/works.tar']);run(['docker','exec',container,'tar','-xf','/tmp/works.tar','-C','/workspace'])
  manifest=run(['docker','exec',container,'env','-i','HOME=/tmp/task013-provision','PATH=/usr/local/bin:/usr/bin:/bin','/usr/local/bin/python','-c',setup],timeout=400)
  (evidence/'arm64-provision-manifest.json').write_text(manifest+'\n')
  run(['docker','network','disconnect','bridge',container]);inspection=json.loads(run(['docker','inspect',container]))[0]
  assert inspection['Mounts']==[] and not inspection['NetworkSettings']['Networks'];report.update(mounts=[],networks_after_provision={})
  report['local_image']=run(['docker','commit',container],timeout=90);report['result']='provisioned_without_client_execution'
except Exception as error:report['error']=repr(error);report['result']='failed'
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (evidence/'arm64-provision.json').write_text(json.dumps(report,indent=2)+'\n');(evidence/'arm64-provision-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report.get('result')=='provisioned_without_client_execution' else 1)
