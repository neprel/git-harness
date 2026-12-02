"""Metadata only: never execute tmux or a native client."""
import hashlib,json,os,shutil
from pathlib import Path
out=Path('/evidence');out.mkdir()
value=shutil.which('tmux',path='/usr/local/bin:/usr/bin:/bin')
report={'scope':'isolated image file metadata only','native_invocations':0,'tmux_invocations':0,'tmux':None,'tmp_tmux_entries':[p.name for p in Path('/tmp').glob('tmux-*')]}
if value:
 p=Path(value)
 report['tmux']={'path':value,'resolved':str(p.resolve()),'executable':os.access(p,os.X_OK),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(out/'metadata.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
