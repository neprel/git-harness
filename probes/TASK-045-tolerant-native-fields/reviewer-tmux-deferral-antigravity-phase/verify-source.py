import ast
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parents[3]
worker = root / 'probes/TASK-045-tolerant-native-fields/tmux-deferral-antigravity-phase-implementation'
out = Path(__file__).parent
commit = '1d21743d7e5ad43796b41a18dc7bf130b2151c01'
def git(*args):
    return subprocess.check_output(['git', '-C', str(root), *args])
def sha(data):
    return hashlib.sha256(data).hexdigest()
def dump(node):
    return ast.dump(node, include_attributes=False)
def tree(revision, path):
    return ast.parse(git('show', revision + ':' + path))
source = json.loads((worker / 'source.json').read_text())
files = source['product_files'] | source['workflow_files']
assert len(files) == 440
assert sha((worker / 'source.json').read_bytes()) == '33fbcb551d88998669be1d23fcc2c91b96a11920e4ca319f9e021d44873520a2'
assert git('rev-parse', 'HEAD').decode().strip() == commit
paths = json.loads((worker / 'source-freeze-paths.json').read_text())
assert git('diff-tree', '--no-commit-id', '--name-only', '-r', commit).decode().splitlines() == paths
for path, digest in files.items():
    assert sha((root / path).read_bytes()) == digest, path
    assert sha(git('show', commit + ':' + path)) == digest, path
    if path not in paths:
        assert sha(git('show', commit + '^:' + path)) == digest, path
assert not git('diff', '--cached', '--name-only').strip()
assert sha((root / 'LICENSE').read_bytes()) == 'fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341'
assert sha((root / '.github/workflows/release.yml').read_bytes()) == source['release_unchanged_sha256']

class NormalizeClaude(ast.NodeTransformer):
    def visit_ClassDef(self, node):
        node.body = [item for item in node.body if not isinstance(item, ast.FunctionDef) or item.name != 'message_when_ready']
        return self.generic_visit(node)
    def visit_Call(self, node):
        self.generic_visit(node)
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'message_when_ready':
            node.func.attr = 'cli'
            node.args = [ast.Constant('message'), node.args[1]]
        return node
for path in paths[1:3]:
    assert dump(tree(commit+'^', path)) == dump(NormalizeClaude().visit(tree(commit, path))), path

agy = paths[0]
old, new = tree(commit+'^', agy), tree(commit, agy)
def excluding(module, names):
    return ast.Module(body=[n for n in module.body if not isinstance(n, ast.FunctionDef) or n.name not in names], type_ignores=[])
assert dump(excluding(old, {'_run', 'invoke'})) == dump(excluding(new, {'_run', 'invoke'}))
def named(module, name):
    return next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == name)
oldrun, newrun = named(old, '_run'), named(new, '_run')
def popen(function):
    return next(n for n in ast.walk(function) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'Popen')
assert dump(popen(oldrun)) == dump(popen(newrun))
def selector_body(function):
    return next(n for n in ast.walk(function) if isinstance(n, ast.With))
assert dump(selector_body(oldrun)) == dump(selector_body(newrun))
for path in paths[3:]:
    before = {n.name: dump(n) for n in tree(commit+'^', path).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    after = {n.name: dump(n) for n in tree(commit, path).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    assert all(after.get(k) == v for k,v in before.items()), path

xml = {}
for label, directory, filename, expected in [('worker_full',worker,'portable.xml',5464),('worker_focused',worker,'focused.xml',182),('reviewer_focused',out,'focused.xml',109),('reviewer_transport',out,'actual-transport-control.xml',2)]:
    suites = ET.parse(directory / filename).getroot()
    cases = list(suites.iter('testcase'))
    assert len(cases) == expected
    assert not any(c.find(tag) is not None for c in cases for tag in ('failure','error','skipped'))
    xml[label] = {'passed':expected,'failures':0,'errors':0,'skipped':0,'sha256':sha((directory/filename).read_bytes())}
totals = json.loads((worker / 'coverage.json').read_text())['totals']
branch = 100 * totals['covered_branches'] / totals['num_branches']
assert abs(branch - 85.8048608665023) < 1e-9
result = {'revision':commit,'manifest_sha256':sha((worker/'source.json').read_bytes()),'verified_git_and_disk_files':440,'exact_changed_paths':paths,'other435_unchanged':True,'empty_index':True,'license_release_ci_prior232_unchanged':True,'ast_claude_only_helper_and_two_positive_calls':True,'ast_agy_other_functions_classes_imports_unchanged':True,'ast_agy_popen_arguments_and_main_selector_body_unchanged':True,'ast_existing_unit_definitions_unchanged':True,'xml':xml,'branch_coverage':branch,'total_coverage':totals['percent_covered']}
(out / 'source-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
