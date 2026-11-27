"""Audit the owner-authorized artifact migration; run from repository root."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'probes/TASK-020'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def normalize(text):
    return re.sub(r'(?<![A-Za-z0-9])AS-(\d{3})(?!\d)', r'TASK-\1',
                  re.sub(r'AS-SPEC-(\d{3})', r'CHANGE-\1', text))

def metadata(text):
    header = text.split('---', 2)[1]
    return dict(re.findall(r'^([a-z_]+):\s*(.*)$', header, re.M))

baseline = json.loads((BASE / 'baseline.json').read_text())
errors = []
protected = []
preserved = []
# These documented edits exceed mechanical substitution and receive separate review.
editorial = {'AGENTS.md', 'tasks/COORDINATION.md', 'works/docs/interfaces.md', 'specs/current/git-harness/FEATURE-003.md'}
for item in baseline['files']:
    path = ROOT / item['after']
    if not path.is_file():
        errors.append(f'Missing migrated file: {item["after"]}')
        continue
    actual = digest(path.read_bytes())
    if item['after'] not in editorial and actual != item['expected_sha256']:
        errors.append(f'Unexpected content change: {item["after"]}')
    if item['protected']:
        if actual != item['before_sha256']:
            errors.append(f'Upstream/protected bytes changed: {item["after"]}')
        protected.append(item['after'])
    else:
        preserved.append(item['after'])
    if item['before'] != item['after'] and (ROOT / item['before']).exists():
        errors.append(f'Old migrated path remains: {item["before"]}')

tasks = {}
for path in (ROOT / 'tasks').rglob('TASK-*.md'):
    record = metadata(path.read_text())
    ident = record['id']
    if ident in tasks:
        errors.append(f'Duplicate task: {ident}')
    if path.stem != ident or not re.fullmatch(r'TASK-\d{3}', ident):
        errors.append(f'Task filename/ID mismatch: {path}')
    tasks[ident] = (path, record)
expected_original = {f'TASK-{n:03}' for n in range(1, 20)}
if set(tasks) != expected_original | {'TASK-020'}:
    errors.append('Original task numbers or migration task missing/extra')

graph = {}
for ident, (path, record) in tasks.items():
    graph[ident] = json.loads(record['depends_on'])
    for dep in graph[ident]:
        if dep not in tasks:
            errors.append(f'Missing dependency: {ident} -> {dep}')
active, complete = set(), set()
def visit(node):
    if node in active:
        errors.append(f'Dependency cycle: {node}')
        return
    if node in complete or node not in graph:
        return
    active.add(node)
    for dep in graph[node]:
        visit(dep)
    active.remove(node)
    complete.add(node)
for node in graph:
    visit(node)

# Compare every old task's full metadata and lifecycle location to the baseline commit.
for item in baseline['files']:
    if re.fullmatch(r'tasks/.*/AS-\d{3}\.md', item['before']):
        original = subprocess.check_output(['git', 'show', f'{baseline["baseline_commit"]}:{item["before"]}'], cwd=ROOT).decode()
        expected = metadata(normalize(original))
        actual = metadata((ROOT / item['after']).read_text())
        if expected != actual:
            errors.append(f'Changed original task metadata: {item["after"]}')

plan = (ROOT / 'specs/current/git-harness/TASK.md').read_text()
nodes = dict(re.findall(r'(\w+)\["(TASK-\d{3}):[^\n]*"\]', plan))
actual_edges = {(nodes[a], nodes[b]) for a, b in re.findall(r'^\s*(\w+) --> (\w+)\s*$', plan, re.M)}
expected_edges = {(dep, task) for task, deps in graph.items() if task in expected_original for dep in deps}
if set(nodes.values()) != expected_original or actual_edges != expected_edges:
    errors.append('Product diagram differs from authoritative task graph')

files = [ROOT / p for p in subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=ROOT).decode().split('\0') if p]
# The audit's own baseline intentionally records old names for preservation proof.
exclude = {BASE / 'baseline.json', BASE / 'verify.py', BASE / 'verification.json'}
markdown_links = 0
artifact_refs = 0
for path in sorted(set(files)):
    if not path.is_file() or path in exclude:
        continue
    try:
        text = path.read_text()
    except UnicodeDecodeError:
        continue
    if re.search(r'(?<![A-Za-z0-9])AS-\d{3}|AS-SPEC-\d{3}', text):
        errors.append(f'Old identifier in maintained file: {path.relative_to(ROOT)}')
    for ref in re.findall(r'(?<![A-Za-z0-9])TASK-\d{3}(?!\d)', text):
        artifact_refs += 1
        if ref not in tasks:
            errors.append(f'Unresolved task ID {ref} in {path.relative_to(ROOT)}')
    if path.suffix == '.md':
        for feature in re.findall(r'(?<![A-Za-z0-9])FEATURE-\d{3}(?!\d)', text):
            if not list((ROOT / 'specs/current').glob(f'*/{feature}.md')):
                errors.append(f'Unresolved feature ID: {feature} in {path.relative_to(ROOT)}')
        for change in re.findall(r'(?<![A-Za-z0-9])CHANGE-\d{3}(?!\d)', text):
            matches = [p for parent in ['specs/changes', 'specs/archive'] for p in (ROOT / parent).glob(f'{change}-*')]
            if len(matches) != 1:
                errors.append(f'Unresolved change ID: {change} in {path.relative_to(ROOT)}')
        for ref in re.findall(r'\]\(([^)]+)\)', text):
            target = ref.split('#', 1)[0]
            if not target or re.match(r'[a-z]+:|^/|[{}<>]', target):
                continue
            markdown_links += 1
            if not (path.parent / target).exists():
                errors.append(f'Broken local Markdown link: {path.relative_to(ROOT)} -> {target}')

for path in (ROOT / 'probes').iterdir():
    if path.is_dir() and path.name not in tasks:
        errors.append(f'Probe directory has no task: {path.name}')
for parent in ['specs/changes', 'specs/archive']:
    identifiers = []
    for path in (ROOT / parent).iterdir():
        if not path.is_dir():
            continue
        if not re.fullmatch(r'CHANGE-\d{3}-[a-z0-9]+(?:-[a-z0-9]+)*', path.name):
            errors.append(f'Invalid change directory: {path.relative_to(ROOT)}')
        identifiers.append(path.name.split('-', 2)[1])
    # Global uniqueness is checked below as well.
all_changes = [p for parent in ['specs/changes', 'specs/archive'] for p in (ROOT / parent).iterdir() if p.is_dir()]
change_ids = [p.name.split('-', 2)[1] for p in all_changes]
if len(change_ids) != len(set(change_ids)):
    errors.append('Duplicate change IDs')
for directory in (ROOT / 'specs/current').iterdir():
    features = list(directory.glob('FEATURE-*.md'))
    if any(not re.fullmatch(r'FEATURE-\d{3}', p.stem) for p in features):
        errors.append(f'Invalid feature identifier under {directory}')

report = {'result': 'passed' if not errors else 'failed', 'baseline_commit': baseline['baseline_commit'],
          'original_tasks': 19, 'total_tasks': len(tasks), 'original_graph_edges': len(expected_edges),
          'dag': not any('cycle' in e for e in errors), 'markdown_links_checked': markdown_links,
          'task_references_checked': artifact_refs, 'protected_files': protected,
          'preserved_files_checked': len(preserved), 'documented_editorial_exceptions': sorted(editorial),
          'scope': 'Repository-managed task IDs, metadata, DAG/diagram, local Markdown links, and preserved baseline bytes. Historical command outputs and original external paths remain historical evidence, not live repository links.',
          'errors': sorted(set(errors))}
(BASE / 'verification.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k not in {'protected_files'}}, indent=2))
raise SystemExit(bool(errors))
