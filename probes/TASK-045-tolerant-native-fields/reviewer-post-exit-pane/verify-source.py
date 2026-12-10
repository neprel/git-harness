import ast
import collections
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

root=Path(__file__).resolve().parents[3]
worker=root/'probes/TASK-045-tolerant-native-fields/post-exit-pane-implementation'
out=Path(__file__).parent
revision='dd664337deb5e2c4b989b70a84382e50edd8a72d'
def git(*args):
    return subprocess.check_output(['git','-C',str(root),*args])
def sha(data):
    return hashlib.sha256(data).hexdigest()
def dump(node):
    return ast.dump(node,include_attributes=False)
def tree(rev,path):
    return ast.parse(git('show',rev+':'+path))
s=json.loads((worker/'source.json').read_text());files=s['product_files']|s['workflow_files']
assert len(files)==440
assert sha((worker/'source.json').read_bytes())=='13e23829782c63f486f85615be20aeabb19ceb5688866f2119cb60af1c1d6fe3'
assert sha((worker/'source-freeze-paths.json').read_bytes())=='75faaa0f1bc4f62cd10e2280e37695bcdea9a39ae5087f75769d34eb9bb92076'
assert sha((worker/'source.patch').read_bytes())=='a841da778994f7463b0a3310efd788d46ab6ceabce110c74b13d133c6caefe2c'
paths=json.loads((worker/'source-freeze-paths.json').read_text())
assert git('rev-parse','HEAD').decode().strip()==revision
assert git('diff-tree','--no-commit-id','--name-only','-r',revision).decode().splitlines()==paths
for path,digest in files.items():
    assert sha((root/path).read_bytes())==digest,path
    assert sha(git('show',revision+':'+path))==digest,path
    if path not in paths:
        assert sha(git('show',revision+'^:'+path))==digest,path
assert not git('diff','--cached','--name-only').strip()
assert sha((root/'LICENSE').read_bytes())=='fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341'
assert sha((root/'.github/workflows/release.yml').read_bytes())==s['release_unchanged_sha256']
old,new=tree(revision+'^',paths[0]),tree(revision,paths[0])
def function(module,name):
    return next(n for n in ast.walk(module) if isinstance(n,ast.FunctionDef) and n.name==name)
before,after=function(old,'screen'),function(new,'screen')
after.args=before.args
i=next(i for i,n in enumerate(after.body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='ended_without_pid')
prior_i=next(i for i,n in enumerate(before.body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Attribute) and n.targets[0].attr=='pane')
assert isinstance(after.body[i+1],ast.If)
after.body[i:i+2]=[before.body[prior_i]]
oldloop=next(n for n in before.body if isinstance(n,ast.For))
newloop=next(n for n in after.body if isinstance(n,ast.For))
newloop.iter=oldloop.iter
next(n for n in ast.walk(newloop) if isinstance(n,ast.If)).test=next(n for n in ast.walk(oldloop) if isinstance(n,ast.If)).test
class RemovePostExit(ast.NodeTransformer):
    def __init__(self):self.count=0
    def visit_Call(self,node):
        self.generic_visit(node)
        if isinstance(node.func,ast.Attribute) and node.func.attr=='screen' and node.keywords:
            assert len(node.keywords)==1 and node.keywords[0].arg=='after_exit' and isinstance(node.keywords[0].value,ast.Constant) and node.keywords[0].value.value is True
            node.keywords=[];self.count+=1
        return node
normalizer=RemovePostExit();new=normalizer.visit(new)
assert normalizer.count==2 and dump(old)==dump(new)
oldtests,newtests=tree(revision+'^',paths[1]),tree(revision,paths[1])
newfuncs={n.name:n for n in newtests.body if isinstance(n,ast.FunctionDef)}
for original in (n for n in oldtests.body if isinstance(n,ast.FunctionDef)):
    oldasserts=collections.Counter(dump(n) for n in ast.walk(original) if isinstance(n,ast.Assert))
    newasserts=collections.Counter(dump(n) for n in ast.walk(newfuncs[original.name]) if isinstance(n,ast.Assert))
    assert not oldasserts-newasserts,original.name
xml={}
for label,directory,name,count in [('worker_full',worker,'portable.xml',5489),('worker_focused',worker,'focused.xml',167),('reviewer_focused',out,'focused.xml',103)]:
    cases=list(ET.parse(directory/name).getroot().iter('testcase'))
    assert len(cases)==count
    assert not any(c.find(tag) is not None for c in cases for tag in ('failure','error','skipped'))
    xml[label]={'passed':count,'failures':0,'errors':0,'skipped':0,'sha256':sha((directory/name).read_bytes())}
totals=json.loads((worker/'coverage.json').read_text())['totals']
branch=100*totals['covered_branches']/totals['num_branches'];assert abs(branch-85.8048608665023)<1e-9
result={'revision':revision,'manifest_sha256':sha((worker/'source.json').read_bytes()),'exact_paths':paths,'git_and_disk_verified_files':440,'other438_and_all112_product_files_unchanged':True,'controller_entire_ast_identical_except_explicit_mode_pid_selection_and_two_call_keywords':True,'prior_unit_assertions_retained_per_original_function':True,'license_release_ci_defaults_prior_fixes_unchanged':True,'index_empty':True,'xml':xml,'branch_coverage':branch,'total_coverage':totals['percent_covered']}
(out/'source-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
