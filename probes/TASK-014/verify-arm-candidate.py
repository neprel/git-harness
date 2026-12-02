"""Inspect existing locked ARM addon and architecture-independent Pi entry; no execute."""
import base64,hashlib,io,json,tarfile,urllib.request
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-014';meta=json.loads((out/'npm-clipboard-linux-arm64-gnu.json').read_text());assert meta['version']=='0.3.9' and meta['cpu']==['arm64'] and meta['os']==['linux']
with urllib.request.urlopen(meta['dist']['tarball'],timeout=20) as response:raw=response.read(32*1024**2+1)
assert len(raw)<=32*1024**2
algorithm,digest=meta['dist']['integrity'].split('-',1);assert algorithm=='sha512' and base64.b64encode(hashlib.sha512(raw).digest()).decode()==digest
members=[]
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
 for item in archive.getmembers():
  if not item.isfile() or not item.name.endswith('.node'):continue
  data=archive.extractfile(item).read();assert data[:6]==b'\x7fELF\x02\x01' and int.from_bytes(data[18:20],'little')==183
  members.append({'path':item.name,'bytes':len(data),'elf_machine':183,'sha256':hashlib.sha256(data).hexdigest()})
assert members
cli=out/'npm-source/dist/cli.js';assert cli.read_bytes().startswith(b'#!/usr/bin/env node\n')
report={'pin':'@earendil-works/pi-coding-agent@0.80.6','lock_sha256':hashlib.sha256((root/'works/tests/native/locks/pi.json').read_bytes()).hexdigest(),'proposed_linux_arm_selector':'node_modules/.bin/pi','resolved_entry':'node_modules/@earendil-works/pi-coding-agent/dist/cli.js','entry_sha256':hashlib.sha256(cli.read_bytes()).hexdigest(),'entry_is_node_javascript':True,'required_node':'>=22.19.0','existing_node_pin':'22.19.0','optional_arm_addon':{'name':meta['name'],'version':meta['version'],'integrity':meta['dist']['integrity'],'archive_sha256':hashlib.sha256(raw).hexdigest(),'members':members},'native_execution':False,'install':False,'product_changes':False,'support_claim':False}
(out/'arm-candidate-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='optional_arm_addon'},indent=2))
