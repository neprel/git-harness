"""Read locked official archive, verify SRI and ELF; never extract/execute."""
import base64,hashlib,json,tarfile,tempfile,time,urllib.request
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-013';metadata=json.loads((out/'npm-cli-linux-arm64.json').read_text());dist=metadata['dist'];deadline=time.monotonic()+150
with tempfile.TemporaryDirectory(prefix='task013-artifact-') as tmp:
 path=Path(tmp)/'artifact.tgz';digest=hashlib.sha512();size=0
 with urllib.request.urlopen(dist['tarball'],timeout=20) as response,path.open('xb') as stream:
  while chunk:=response.read(1024**2):
   size+=len(chunk);assert size<=200*1024**2 and time.monotonic()<deadline
   stream.write(chunk);digest.update(chunk)
 assert 'sha512-'+base64.b64encode(digest.digest()).decode()==dist['integrity']
 with tarfile.open(path) as archive:
  members=archive.getmembers();assert all(not Path(x.name).is_absolute() and '..' not in Path(x.name).parts for x in members)
  member=archive.getmember('package/bin/opencode');assert member.isfile()
  with archive.extractfile(member) as stream:
   header=stream.read(20);assert header[:6]==b'\x7fELF\x02\x01' and int.from_bytes(header[18:20],'little')==183
   executable=hashlib.sha256(header)
   while chunk:=stream.read(1024**2):executable.update(chunk)
 report={'result':'verified_without_extraction_or_execution','version':metadata['version'],'url':dist['tarball'],'integrity':dist['integrity'],'archive_bytes':size,'member':member.name,'binary_bytes':member.size,'executable_sha256':executable.hexdigest(),'elf_machine':183,'members':[{'path':x.name,'size':x.size,'type':x.type.decode()} for x in members]}
(out/'arm-artifact-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
