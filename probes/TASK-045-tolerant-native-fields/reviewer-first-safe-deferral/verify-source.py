import ast
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parents[3]
worker = root / 'probes/TASK-045-tolerant-native-fields/first-safe-deferral-implementation'
out = Path(__file__).parent
revision = '13bad04435eb6bf258d7b283f71f8ca8c279d044'
def git(*args):
    return subprocess.check_output(['git','-C',str(root),*args])
def sha(data):
    return hashlib.sha256(data).hexdigest()
def dump(node):
    return ast.dump(node,include_attributes=False)
def tree(rev,path):
    return ast.parse(git('show',rev+':'+path))

s=json.loads((worker/'source.json').read_text())
files=s['product_files']|s['workflow_files']
assert len(files)==440
assert sha((worker/'source.json').read_bytes())=='279f0b685f2aecf608673a2c3de9d57e3dddc2afb949a90dd85e7bd9f92aaef5'
assert sha((worker/'source-freeze-paths.json').read_bytes())=='ef88ccc9b289a5a61fb61e5e84764c8f986dd65f1404f9d6d02a528b1d30e572'
assert sha((worker/'source.patch').read_bytes())=='1f8ef14a0a7c46b22d05ad67dc009fda01758447e350918c3519da576d26a769'
paths=json.loads((worker/'source-freeze-paths.json').read_text())
assert git('rev-parse','HEAD').decode().strip()==revision
assert git('diff-tree','--no-commit-id','--name-only','-r',revision).decode().splitlines()==paths
for f,h in files.items():
    assert sha((root/f).read_bytes())==h,f
    assert sha(git('show',revision+':'+f))==h,f
    if f not in paths:
        assert sha(git('show',revision+'^:'+f))==h,f
assert not git('diff','--cached','--name-only').strip()
assert sha((root/'LICENSE').read_bytes())=='fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341'
assert sha((root/'.github/workflows/release.yml').read_bytes())==s['release_unchanged_sha256']
old,new=tree(revision+'^',paths[0]),tree(revision,paths[0])
def classification(module):
    helper=next(n for n in ast.walk(module) if isinstance(n,ast.FunctionDef) and n.name=='message_when_ready')
    handler=next(n for n in ast.walk(helper) if isinstance(n,ast.ExceptHandler) and isinstance(n.type,ast.Name) and n.type.id=='RuntimeError')
    assert len(handler.body)==3 and isinstance(handler.body[1],ast.If)
    return handler
classification(new).body[1]=classification(old).body[1]
assert dump(old)==dump(new)
before,after=tree(revision+'^',paths[1]),tree(revision,paths[1])
oldfuncs={n.name:n for n in before.body if isinstance(n,ast.FunctionDef)}
newfuncs={n.name:n for n in after.body if isinstance(n,ast.FunctionDef)}
for name,node in oldfuncs.items():
    if name=='test_positive_definite_pre_paste_refusal_waits_then_accepts_once':
        continue
    node.decorator_list=[];newfuncs[name].decorator_list=[]
    assert dump(node)==dump(newfuncs[name]),name
xml={}
for label,directory,name,count in [('worker_full',worker,'portable.xml',5473),('worker_focused',worker,'focused.xml',92),('reviewer_focused',out,'focused.xml',76)]:
    cases=list(ET.parse(directory/name).getroot().iter('testcase'))
    assert len(cases)==count
    assert not any(c.find(tag) is not None for c in cases for tag in ('failure','error','skipped'))
    xml[label]={'passed':count,'failures':0,'errors':0,'skipped':0,'sha256':sha((directory/name).read_bytes())}
totals=json.loads((worker/'coverage.json').read_text())['totals']
branch=100*totals['covered_branches']/totals['num_branches']
assert abs(branch-85.8048608665023)<1e-9
result={'revision':revision,'manifest_sha256':sha((worker/'source.json').read_bytes()),'exact_paths':paths,'git_and_disk_verified_files':440,'unchanged_other_files':438,'unchanged_product_src_files':sum(f.startswith('works/src/') for f in files),'controller_entire_ast_identical_except_one_runtimeerror_classification_if':True,'existing_other_unit_function_bodies_unchanged':True,'license_release_ci_defaults_prior232_and1d_unchanged':True,'index_empty':True,'xml':xml,'branch_coverage':branch,'total_coverage':totals['percent_covered']}
(out/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
