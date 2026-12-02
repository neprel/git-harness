"""Setup only: add unchanged locked Pi to verified prerequisite image; no execution."""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
root=Path.cwd().parent;evidence=root/'probes/TASK-014'
parser=argparse.ArgumentParser();parser.add_argument('--revision',required=True);args=parser.parse_args()
commands=[];container=None
base='sha256:91efc2935becd03542da0ae3fce08cde1f31ffbebe845375228f62d9b266bddb'
report={'native_client_invocations':0,'base_image':base}
def run(argv,timeout=60):
 r=subprocess.run(argv,capture_output=True,text=True,timeout=timeout);commands.append({'argv':argv,'exit':r.returncode,'stderr':r.stderr})
 if r.returncode:raise RuntimeError(r.stderr+r.stdout)
 return r.stdout.strip()
setup="import json,sys,struct,platform\nfrom pathlib import Path\nsys.path.insert(0,'/workspace/works')\nfrom tests.support.provisioning import install_client,sha256,NODE_VERSION\npath=Path('/opt/native/manifest.json');manifest=json.loads(path.read_text());node=Path(manifest['node']['directory'])\nassert manifest['node']['version']==NODE_VERSION=='22.19.0'\nassert sha256(node/'bin/node')==manifest['node']['sha256']\nnode_header=(node/'bin/node').open('rb').read(64)\nassert node_header[:6]==b'\\x7fELF\\x02\\x01' and int.from_bytes(node_header[18:20],'little')==183\nrecord=install_client(node,Path('/opt/native/pi'),'pi',Path('/workspace/works/tests/native/locks'),architecture='aarch64')\nexe=Path(record['executable']);assert str(exe)=='/opt/native/pi/node_modules/@earendil-works/pi-coding-agent/dist/cli.js'\nassert sha256(exe)=='af302f231437eaf6f37691bce4b34234fcb626bcb5eb3910d4fc3f6519bf78ca'\nassert exe.read_bytes().startswith(b'#!/usr/bin/env node\\n')\naddon=exe.parents[1]/'node_modules/@mariozechner/clipboard-linux-arm64-gnu/clipboard.linux-arm64-gnu.node'\nassert addon.is_file() and sha256(addon)=='38ce36bb76a741d23d3bcedafd4f84965ed9b7e12aef30f80cfb2b07035df0cf'\nheader=addon.open('rb').read(64);assert header[:6]==b'\\x7fELF\\x02\\x01' and int.from_bytes(header[18:20],'little')==183\nrecord.update(platform=sys.platform,architecture=platform.machine(),entry_kind='node_javascript',node_elf_machine=183,optional_arm_addon={'path':str(addon),'sha256':sha256(addon),'elf_machine':183})\nassert platform.machine()=='aarch64'\nmanifest['clients']['pi']=record\npath.write_text(json.dumps(manifest,indent=2)+'\\n')\nprint(json.dumps(manifest,indent=2))\n"
try:
 report['source']=run(['git','-C',str(root),'rev-parse',args.revision])
 with tempfile.TemporaryDirectory(prefix='task014-provision-') as tmp:
  archive=Path(tmp)/'works.tar';run(['git','-C',str(root),'archive','-o',str(archive),report['source'],'works']);report['source_archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest()
  container=run(['docker','create','--platform','linux/arm64','--init','--cpus','2','--memory','2g','--pids-limit','256','--cap-drop','ALL','--cap-add','SYS_PTRACE','--security-opt','no-new-privileges','--workdir','/workspace/works','--entrypoint','/bin/sh',base,'-c','exec sleep infinity'])
  run(['docker','start',container]);run(['docker','cp',str(archive),container+':/tmp/works.tar']);run(['docker','exec',container,'tar','-xf','/tmp/works.tar','-C','/workspace'])
  manifest=run(['docker','exec',container,'env','-i','HOME=/tmp/task014-provision','PATH=/usr/local/bin:/usr/bin:/bin','/usr/local/bin/python','-c',setup],timeout=400)
  (evidence/'arm64-provision-manifest.json').write_text(manifest+'\n')
  run(['docker','network','disconnect','bridge',container]);inspection=json.loads(run(['docker','inspect',container]))[0]
  assert inspection['Mounts']==[] and not inspection['NetworkSettings']['Networks'];report.update(mounts=[],networks_after_provision={})
  report['local_image']=run(['docker','commit',container],timeout=90);report['result']='provisioned_without_client_execution'
except Exception as error:report['error']=repr(error);report['result']='failed'
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (evidence/'arm64-provision.json').write_text(json.dumps(report,indent=2)+'\n');(evidence/'arm64-provision-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report.get('result')=='provisioned_without_client_execution' else 1)
