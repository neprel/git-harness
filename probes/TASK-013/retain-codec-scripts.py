"""Recover overwritten probe variants and require their recorded exact hashes."""
import ast
import hashlib
import json
from pathlib import Path
root=Path(__file__).parent
s4=(root/'native-codec4-exact.py').read_text()
def controller(script):
 return next(n for n in ast.walk(ast.parse(script)) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('"""One explicitly'))
def swap(script,n,value):return script.replace(ast.get_source_segment(script,n),repr(value),1)
c4=controller(s4)
c3=c4.value.replace(' from git_harness.history import EventKind,MessageContent\n from dataclasses import replace\n',' from git_harness.history import EventKind\n')
a=c3.index(' rich=tuple(');b=c3.index("  clone_id=",a)
c3=c3[:a]+" for name,selected in [('rich',tuple(e for e in source.events if e.kind != EventKind.COMPACTION)),('summary',source.events)]:\n"+c3[b:]
s3=swap(s4,c4,c3)
a=s3.index('  rich_messages=');b=s3.index("  report['native_transfer_context_verified']=True",a)
s3=s3[:a]+s3[b:]
codecnode=next(n for n in ast.walk(ast.parse(s3)) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('"""Pinned 2.0.23 public transfer codec'))
oldcodec=codecnode.value.replace('                status="completed", reason="manual", model=model, summary=content.summary, recent=""\n            )\n            records.append(record)', '                status="completed", reason="manual", model=model, summary=content.summary, recent=""\n            )\n            record["time"]["completed"] = milliseconds\n            records.append(record)')
s2=swap(s3,codecnode,oldcodec).replace(hashlib.sha256(codecnode.value.encode()).hexdigest(),hashlib.sha256(oldcodec.encode()).hexdigest())
c2=controller(s2)
c1=c2.value
for line in c1.splitlines(keepends=True):
 if "-payload.json" in line or "-readback.json" in line:c1=c1.replace(line,'')
c1=c1.replace("except Exception as error:\n import traceback\n report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()", "except Exception as error:report['result']='failed';report['error']=repr(error)")
s1=swap(s2,c2,c1)
for name,script in [('native-codec',s1),('native-codec2',s2),('native-codec3',s3),('native-codec4',s4)]:
 actual=hashlib.sha256(script.encode()).hexdigest();expected=json.loads((root/name/'driver.json').read_text())['script_sha256']
 assert actual==expected,(name,actual,expected)
 (root/(name+'-exact.py')).write_text(script)
 print(name,actual)
