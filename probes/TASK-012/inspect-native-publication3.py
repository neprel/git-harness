"""Static pinned blob inspection only; Docker container is never started."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

IMAGE = 'sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a'
EXPECTED = 'cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b'
dest = Path('../probes/TASK-012/native-publication-static3')
dest.mkdir()
report = {'image':IMAGE,'native_invocations':0,'container_started':False}
commands=[];container=None

def run(args):
    result=subprocess.run(args,capture_output=True,text=True,timeout=30)
    commands.append({'argv':args,'exit':result.returncode,'stderr':result.stderr})
    assert result.returncode==0,result.stderr
    return result.stdout.strip()

try:
    container=run(['docker','create','--network','none','--entrypoint','/bin/true',IMAGE])
    with tempfile.TemporaryDirectory(prefix='task012-static-blob-') as temporary:
        private=Path(temporary)
        run(['docker','cp',container+':/opt/native/manifest.json',str(private/'manifest.json')])
        record=json.loads((private/'manifest.json').read_text())['clients']['claude']
        assert record['version']=='2.1.295'
        path=private/'static-blob.bin'
        run(['docker','cp',container+':'+record['executable'],str(path)])
        data=path.read_bytes()
        assert hashlib.sha256(data).hexdigest()==EXPECTED
        report['blob_sha256']=EXPECTED
        needle=b"listAllLiveSessions"
        positions=[];start=200000000
        while (index:=data.find(needle,start))>=0:
            positions.append(index);start=index+len(needle)
        index=positions[-1]
        beginning=data.rfind(b"\x00",0,index)+1
        end=data.find(b"\x00",index)
        module=data[beginning:end]
        record={"last_offset":index,"beginning":beginning,"end":end,"bytes":len(module),
                "module_sha256":hashlib.sha256(module).hexdigest(),
                "last_context":data[index-160:index+500].decode("utf-8",errors="replace"),
                "module_prefix":module[:26000].decode("utf-8",errors="replace"),
                "module_suffix":module[-1200:].decode("utf-8",errors="replace")}
        (dest/'module.json').write_text(json.dumps(record,indent=2)+"\n")
        report['result']='static_patterns_extracted_not_a_publication_contract'
except Exception as error:
    report.update(result='failed',error=repr(error))
finally:
    if container:
        run(['docker','rm',container]);report['container_removed']=True
    (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    (dest/'commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps(report,indent=2))
