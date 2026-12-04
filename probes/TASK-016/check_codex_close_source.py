"""Whole-source scope and preserved gate controls for Codex close observation."""
import ast
import copy
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path.cwd().parent
BASE = 'f52d5afd10c098ce251c0025ef4c096c23054b79'
SHA = {'finish': '090b571ff1c4fe745cbf712ad7e90ff47d7c6186004d78175f8703c1eebf8553', 'closed_controller_details': '9c41e3bd522e33fd61db55f4606a255a12027d7836cbfee3c4873517dee72866', 'controller_details': 'e59ae30b077f47e3687d90e6d11541d7a7a5286246b5888deec7e0e2de293871'}


def old(path):
    return ast.parse(subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT))


def same(a, b):
    return ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False)


def pin(source, node, key):
    assert hashlib.sha256(ast.get_source_segment(source, node).encode()).hexdigest() == SHA[key]


path = 'works/tests/native/codex/controller.py'
text = (ROOT / path).read_text()
tree, previous = ast.parse(text), old(path)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'View')
old_cls = next(n for n in previous.body if isinstance(n, ast.ClassDef) and n.name == 'View')
fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == 'finish')
before = next(n for n in old_cls.body if isinstance(n, ast.FunctionDef) and n.name == 'finish')
pin(text, fn, 'finish')
predicate = "self.state['exit'] == expected"
start = next(i for i, n in enumerate(fn.body) if isinstance(n, ast.Assert) and ast.unparse(n.test) == predicate)
old_start = next(i for i, n in enumerate(before.body) if isinstance(n, ast.Assert) and ast.unparse(n.test) == predicate)
assert same(ast.Module(body=fn.body[start:], type_ignores=[]), ast.Module(body=before.body[old_start:], type_ignores=[]))
assert sum(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'limit' for t in n.targets) for n in ast.walk(fn)) == 1
writes = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == 'os.write']
assert len(writes) == 2 and {ast.literal_eval(n.args[1]) for n in writes} == {b'/quit', b'\r'}
cls.body[cls.body.index(fn)] = copy.deepcopy(before)
tree.body = [n for n in tree.body if not (isinstance(n, ast.Import) and len(n.names) == 1 and n.names[0].name == 're')]
assert same(tree, previous)

path = 'works/tests/support/codex_progress.py'
text = (ROOT / path).read_text()
tree, previous = ast.parse(text), old(path)
for name in ('closed_controller_details', 'controller_details'):
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    pin(text, node, name)
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for n in ast.walk(node))
    calls = {ast.unparse(n.func) for n in ast.walk(node) if isinstance(n, ast.Call)}
    assert calls <= {'type','value.get','len','set','re.fullmatch','valid.append','counts.items',
                     'report.get','re.match','kind.group','re.findall','Path','int',
                     'closed_controller_details','view.get','warnings.items','valid.update'}, calls
    replacement = next(n for n in previous.body if isinstance(n, ast.FunctionDef) and n.name == name)
    tree.body[tree.body.index(node)] = copy.deepcopy(replacement)
assert same(tree, previous)

path = 'works/tests/unit/test_codex_progress.py'
tree, previous = ast.parse((ROOT / path).read_text()), old(path)
names = {n.name for n in previous.body if isinstance(n, ast.FunctionDef)}
tree.body = [n for n in tree.body if not (isinstance(n, ast.FunctionDef) and n.name not in names)]
assert same(tree, previous)
paths = subprocess.check_output(['git', 'diff', BASE, '--name-only', '--', 'works', '.github', 'specs'], cwd=ROOT, text=True).splitlines()
assert set(paths) == {'works/tests/native/codex/controller.py', 'works/tests/support/codex_progress.py', path}, paths
assert subprocess.check_output(['git','show',BASE+':LICENSE'],cwd=ROOT) == subprocess.check_output(['git','show','HEAD:LICENSE'],cwd=ROOT)
print(json.dumps({'baseline': BASE, 'source_SHA256': SHA, 'checks': {
    'one_shared_remaining_close_deadline_exact_same_quit_and_one_Enter_after_fresh_echo': True,
    'original_exit_owner_TUI_timer_endpoint_guards_and_remaining_worker_wait_tail_exact': True,
    'all_other_controller_startup_messages_history_main_cleanup_queries_signals_exports_final_gates_exact': True,
    'closed_last_view_exit_presence_None_expected_fixed_warning_and_input_flags_only_no_raw_data': True,
    'original_progress_writer_reader_quotas_and_prior_unit_oracles_unchanged': True,
    'runtime_cycle_renderer_provider_pins_workflows_specs_deps_committed_root_LICENSE_exact': True,
}, 'Native_invocations': 0}, indent=2))
