"""From works/: uv run --locked python ../probes/TASK-028/check_agy_unconfirmed_controls.py."""
import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'f4218e03'


def dump(node):
    return ast.dump(node, include_attributes=False)


def versions(path):
    return (ast.parse(subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT, text=True)),
            ast.parse((ROOT / path).read_text()))


old, new = versions('works/src/git_harness/harnesses/antigravity/native.py')
send = next(x for x in new.body if isinstance(x, ast.FunctionDef) and x.name == 'send_configured')
native_errors = copy.deepcopy(next(x.value for x in ast.walk(send) if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name) and x.targets[0].id == 'classes'))
send_line = next(x.lineno for x in ast.walk(send) if isinstance(x, ast.Call)
                 and isinstance(x.func, ast.Name) and x.func.id == '_unary'
                 and any(isinstance(a, ast.Name) and a.id == '_SEND' for a in x.args))


class RemoveSendFacts(ast.NodeTransformer):
    scope = None

    def visit_NamedExpr(self, node):
        return self.visit(node.value)

    def visit_Import(self, node):
        return None if len(node.names) == 1 and node.names[0].name == 'time' else node

    def visit_FunctionDef(self, node):
        if node.name == 'unverified':
            return None
        previous = self.scope
        self.scope = node.name
        result = self.generic_visit(node)
        self.scope = previous
        return result

    def visit_Assign(self, node):
        if len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in {'stage', 'reply_kind'}:
            return None
        if isinstance(node.targets[0], ast.Tuple) and [x.id for x in node.targets[0].elts] == ['http_status', 'content_type']:
            return None
        if isinstance(node.targets[0], ast.Tuple) and [x.id for x in node.targets[0].elts] == ['started', 'stage', 'budget', 'reply_kind']:
            return ast.parse('started = False').body[0]
        return self.generic_visit(node)

    def visit_Return(self, node):
        if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) and node.value.func.id == 'unverified':
            if self.scope == '_unary':
                return ast.parse('return started, None').body[0]
            return ast.parse('return ConfiguredSend(False)' if node.lineno < send_line
                             else 'return ConfiguredSend(started)').body[0]
        return self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        if node.name == 'error' and any(isinstance(x, ast.Name) and x.id == 'GitHarnessError'
                                      for x in ast.walk(node.type)):
            node.name = None
            node.body = ast.parse('return started, None' if self.scope == '_unary' else 'return ConfiguredSend(started)').body
            return node
        return self.generic_visit(node)


checks = {'native_whole_module_after_passive_reversal': dump(old) == dump(RemoveSendFacts().visit(new))}
old, new = versions('works/src/git_harness/harnesses/antigravity/registration.py')
old_delegate = next(x for x in old.body if isinstance(x, ast.FunctionDef) and x.name == 'delegate')
new_delegate = next(x for x in new.body if isinstance(x, ast.FunctionDef) and x.name == 'delegate')
new_delegate.body[0] = copy.deepcopy(old_delegate.body[0])
new_delegate.body[2:3] = new_delegate.body[2].orelse
new.body = [x for x in new.body if not (isinstance(x, ast.Import) and x.names[0].name == 'tempfile')]
checks['registration_whole_module_after_darwin_branch_removal'] = dump(old) == dump(new)
old, new = versions('works/tests/native/antigravity/controller.py')
callback = next(x for x in new.body if isinstance(x, ast.FunctionDef) and x.name == 'callback_failure_facts')
callback_errors = next(x.value for x in ast.walk(callback) if isinstance(x, ast.Assign) and isinstance(x.targets[0], ast.Name) and x.targets[0].id == 'classes')
checks['send_callback_error_codes_identical'] = dump(native_errors) == dump(callback_errors)
oldmain, newmain = [next(x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == 'main') for t in (old, new)]
for kind in (ast.Assert, ast.If, ast.While):
    def values(tree):
        return [dump(x if kind is ast.Assert else x.test) for x in ast.walk(tree) if isinstance(x, kind)]
    checks['main_' + kind.__name__ + '_unchanged'] = values(oldmain) == values(newmain)

def calls(tree):
    return [dump(x) for x in ast.walk(tree) if isinstance(x, ast.Call)
            and isinstance(x.func, ast.Name) and x.func.id in {
                'call', 'seed_step', 'verify_trigger_history', 'configure', 'events', 'workers', 'stored_step_facts'}]
checks['main_functional_calls_unchanged'] = calls(oldmain) == calls(newmain)
checks['workflow_diff_empty'] = not subprocess.check_output(['git', 'diff', BASE, '--', '.github'], cwd=ROOT)
def assigned(tree, name):
    return next(x.value for x in ast.walk(tree) if isinstance(x, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in x.targets))
old_deadline, new_deadline = assigned(oldmain, 'deadline'), assigned(newmain, 'deadline')
checks['same_45s_deadline_origin'] = (isinstance(new_deadline, ast.BinOp)
    and isinstance(new_deadline.left, ast.Name) and new_deadline.left.id == 'setup_started'
    and dump(old_deadline.right) == dump(new_deadline.right)
    and dump(old_deadline.left) == dump(assigned(newmain, 'setup_started')))
checks['fixture_and_outer_bounds_unchanged'] = not subprocess.check_output(
    ['git', 'diff', BASE, '--', 'works/tests/native/antigravity/protocol.py',
     'works/tests/native/antigravity/capsule.py'], cwd=ROOT)
oldcall, newcall = [next(x for x in t.body if isinstance(x, ast.FunctionDef) and x.name == 'call')
                    for t in (old, new)]
def subprocess_call(tree):
    return next(x for x in ast.walk(tree) if isinstance(x, ast.Call)
                and isinstance(x.func, ast.Attribute) and isinstance(x.func.value, ast.Name)
                and x.func.value.id == 'subprocess' and x.func.attr == 'run')
checks['public_subprocess_arguments_and_5s_unchanged'] = dump(subprocess_call(oldcall)) == dump(subprocess_call(newcall))
class RemoveReadCounters(ast.NodeTransformer):
    def visit_Assign(self, node):
        if any(isinstance(x, ast.Attribute) and x.attr in {'read_calls', 'read_result', 'read_events'}
               for target in node.targets for x in ast.walk(target)):
            return None
        return self.generic_visit(node)
    def visit_AugAssign(self, node):
        if isinstance(node.target, ast.Attribute) and node.target.attr == 'read_calls':
            return None
        return self.generic_visit(node)
oldactor, newactor = [next(x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == 'Actor')
                      for tree in (old, new)]
checks['whole_actor_after_read_counter_removal'] = dump(oldactor) == dump(RemoveReadCounters().visit(copy.deepcopy(newactor)))
checks['report_limits_unchanged'] = not subprocess.check_output(
    ['git', 'diff', BASE, '--', 'works/tests/support/native_isolation.py', 'works/scripts/run_native.py'], cwd=ROOT)
checks['native_invocations'] = 0
print(json.dumps(checks, indent=2))
assert all(v for k, v in checks.items() if k != 'native_invocations')
(ROOT / 'probes/TASK-028/agy-unconfirmed-source-controls.json').write_text(json.dumps(checks, indent=2) + '\n')
