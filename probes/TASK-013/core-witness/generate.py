"""Freeze one committed source overlay and the small native controller/plugin."""
import base64,gzip,hashlib,json,subprocess,sys
from pathlib import Path
root=Path.cwd().parent
folder=root/'probes/TASK-013/core-witness'
revision=sys.argv[1]
archive=subprocess.check_output(['git','-C',str(root),'archive',revision,'works','.github/workflows'])
bootstrap='import base64,gzip,hashlib,io,tarfile\n'
bootstrap+='SOURCE_REVISION='+repr(revision)+'\nARCHIVE_SHA='+repr(hashlib.sha256(archive).hexdigest())+'\n'
bootstrap+='archive=gzip.decompress(base64.b64decode('+repr(base64.b64encode(gzip.compress(archive,mtime=0)).decode())+'))\nassert hashlib.sha256(archive).hexdigest()==ARCHIVE_SHA\n'
bootstrap+="with tarfile.open(fileobj=io.BytesIO(archive)) as source:source.extractall('/workspace',filter='data')\nfrom pathlib import Path\n"
controller=(folder/'controller.py').read_text();plugin=(folder/'tui.ts').read_text()
bootstrap+="Path('/tmp/core-controller.py').write_text("+repr(controller)+")\nPLUGIN="+repr(plugin)+'\n'
bootstrap+=(folder/'probe-body.py').read_text()
(root/'probes/TASK-013/native-core-witness.py').write_text(bootstrap)
print(json.dumps({'source_revision':revision,'archive_sha256':hashlib.sha256(archive).hexdigest(),'controller_sha256':hashlib.sha256(controller.encode()).hexdigest(),'wrapper_sha256':hashlib.sha256(plugin.encode()).hexdigest(),'script_sha256':hashlib.sha256(bootstrap.encode()).hexdigest()}))
