"""Exact fixture C-root label publication requires the existing verified prefix."""
import hashlib
import json
import tempfile
import textwrap
from pathlib import Path
from types import SimpleNamespace as NS
folder=Path(__file__).parent
source=(folder/'owned-core-imported-controller.py').read_text()
start=source.index('        roots = OUT / "selected-root.json"')
end=source.index('\n\n    def pump(',start)
code=compile(textwrap.dedent(source[start:end]),'<exact sealed-root label publication>','exec')
results=[]
for mode in ['sealed_C','ordinary_A','changed_prefix','wrong_expected_sid','wrong_case','short_prefix']:
 with tempfile.TemporaryDirectory(prefix='task011-root-seal-') as tmp:
  out=Path(tmp);native=out/'rollout.jsonl';prefix=b'sealed native prefix\n';native.write_bytes((b'changed\n' if mode=='changed_prefix' else prefix)+b'append-only later bytes\n')
  sid='imported-C' if mode!='ordinary_A' else 'ordinary-A'
  seal={'byte_offset':len(prefix) if mode!='short_prefix' else 999,'prefix_sha256':hashlib.sha256(prefix).hexdigest()}
  self=NS(native=NS(session_id=sid),path=native,cwd=out,state={})
  scope={'OUT':out,'self':self,'target':NS(path=out/'core-c.json'),'name':'wrong' if mode=='wrong_case' else ('new-a' if mode=='ordinary_A' else 'imported-c'),'expected_sid':'wrong' if mode=='wrong_expected_sid' else sid,'report':{'import_setup':{'fresh_sid':'imported-C','seal':seal}},'hashlib':hashlib,'json':json}
  try:exec(code,scope)
  except AssertionError:
   assert mode not in ['sealed_C','ordinary_A']
   assert not (out/'selected-root.json').exists()
   outcome='refused_before_label_publication'
  else:
   assert mode in ['sealed_C','ordinary_A']
   row=json.loads((out/'selected-root.json').read_text())
   assert row.get('sealed_import_sid')==('imported-C' if mode=='sealed_C' else None)
   outcome='sealed_C_label' if mode=='sealed_C' else 'ordinary_root_no_import_label'
  results.append({'case':mode,'outcome':outcome})
print(json.dumps({'result':'passed','native_invocations':0,'Docker_invocations':0,'exact_root_seal_cases':results},indent=2))
