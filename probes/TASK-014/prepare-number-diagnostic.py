"""Demonstrate the pinned native JSON number boundary without a model action."""
import ast
from pathlib import Path
root=Path(__file__).parent;s=(root/'native-history-exact.py').read_text()
needle=" report['result']='passed'"
addition=''' # A separate synthetic native JSON fixture tests the SDK number representation.
 unsafe=[json.loads(line) for line in projected.data.splitlines()]
 unsafe[0]['id']=str(uuid.uuid4());boundary=9007199254740993
 tool=next(block for row in unsafe if row.get('type')=='message' and row.get('message',{}).get('role')=='assistant' for block in row['message']['content'] if block['type']=='toolCall')
 tool['arguments']['_integer_boundary']=boundary
 number_file=workspace.work/'number-boundary.jsonl'
 with number_file.open('xb') as stream:stream.write(b''.join(json.dumps(row,separators=(',',':')).encode()+b'\\n' for row in unsafe))
 original=number_file.read_bytes()
 number_source=sdk_source[:sdk_source.index('console.log')]+"console.log(JSON.stringify(s.getBranch().flatMap(e=>e.type==='message'&&e.message.role==='assistant'?e.message.content:[]).find(b=>b.type==='toolCall').arguments._integer_boundary))"
 count=len(provider.requests)
 number=invoke('sdk-number-boundary',['--input-type=module','-e',number_source,str(number_file)],executable=str(node));assert number.returncode==0
 observed=json.loads(number.stdout);assert observed==9007199254740992 and observed!=boundary
 assert number_file.read_bytes()==original and len(provider.requests)==count
 report['native_json_integer_rounding_confirmed']={'input':boundary,'sdk_json_output':observed,'transcript_bytes_unchanged':True,'extra_model_calls':0}
'''
assert needle in s;s=s.replace(needle,addition+needle,1);ast.parse(s);(root/'native-number-diagnostic.py').write_text(s)
