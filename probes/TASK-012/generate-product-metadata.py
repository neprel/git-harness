import ast
import hashlib
from pathlib import Path
root=Path(__file__).parent
module=(root.parent.parent/'works/src/git_harness/harnesses/claude/metadata.py').read_text()
sha=hashlib.sha256(module.encode()).hexdigest()
s=(root/'native-metadata-phases2-295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  original=ast.get_source_segment(s,node.args[0]);c=node.args[0].value;break
else:raise RuntimeError('controller absent')
c=c.replace("from pathlib import Path\n", "from pathlib import Path\nsys.path.insert(0,'/workspace/works/src')\nfrom git_harness.harnesses.claude.metadata import observe\n",1)
needle=" record['os_cwd']=os.readlink(Path('/proc',str(pid),'cwd'))"
addition="""
 # Exact product module, no invocation of client inside observe.
 observed=observe(home,pid,matching[0]['sessionId'],Path.cwd(),timeout=5)
 record['product_observation']={'pid':observed.pid,'procStart':observed.proc_start,'pidDomain':observed.pid_domain,'executable_sha256':observed.executable_sha256,'cwd':str(observed.cwd),'sessionId':observed.session_id,'status':observed.status}
 assert record['product_observation']['status']==matching[0]['status']
"""
assert needle in c;c=c.replace(needle,needle+addition,1);s=s.replace(original,repr(c),1)
needle="proxy=None;proxy_thread=None;proxy_requests=[]"
assert needle in s
s=s.replace(needle,needle+"\nPath('/workspace/works/src/git_harness/harnesses/claude/metadata.py').write_text("+repr(module)+")\nreport['product_metadata_sha256']="+repr(sha),1)
ast.parse(s);(root/'native-product-metadata295.py').write_text(s)
print(sha)
