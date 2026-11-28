import ast
import hashlib
from pathlib import Path
root=Path(__file__).parent
s=(root/'native-product-codec295.py').read_text()
module=(root.parent.parent/'works/src/git_harness/harnesses/claude/storage.py').read_text()
sha=hashlib.sha256(module.encode()).hexdigest()
needle='from git_harness.harnesses.claude.history import decode,serialize,project_directory_name'
assert needle in s
s=s.replace(needle,"Path('/workspace/works/src/git_harness/harnesses/claude/storage.py').write_text("+repr(module)+")\n"+needle+"\nfrom git_harness.harnesses.claude.storage import materialize,read\nfrom git_harness.harnesses.base import WriteHistoryRequest,ReadHistoryRequest\nfrom git_harness.history import ProjectionBoundary",1)
s=s.replace("report['image_source']=", "report['product_modules']['storage.py']="+repr(sha)+"\nreport['image_source']=",1)
a=s.index(' before,losses=serialize(');b=s.index(' imported=decode(',a)
s=s[:a]+''' projection=ProjectionBoundary(7,len(events),events[-1].event_id)
 written=materialize(WriteHistoryRequest(workspace.work,environment,tuple(events),projection,10))
 assert written.verified and written.projection==projection
 native_id=written.session.session_id;report['session_id']=native_id
 path=written.session.history_path;before=path.read_bytes();losses=written.losses
 verified=read(ReadHistoryRequest(written.session,10),environment)
 assert verified.projection==projection
 report['product_storage']={'readback_verified':True,'projection_revision':projection.canonical_revision,'fresh_native_mode':oct(path.stat().st_mode&0o777)}
''' +s[b:]
s=s.replace("'native_file_publication':'fixture-only, not product storage'", "'native_file_publication':'exact product storage materialize+readback'")
s=s.replace(' delta=decode(after,native_id,workspace.work,imported.cursor)',' delta=read(ReadHistoryRequest(written.session,10,verified.cursor),environment)\n assert delta.projection is None',1)
ast.parse(s);(root/'native-product-storage295.py').write_text(s)
print(sha)
