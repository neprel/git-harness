"""Exact private diagnostic-only delta, from works/, no Native invocation."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'f967a2e9'


def old(path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT).decode()


def now(path):
    return (ROOT / path).read_text()


def dump(value):
    return ast.dump(value, include_attributes=False)


path = 'works/src/git_harness/harnesses/pi/registration.py'
module = ast.parse(now(path))
module.body = [n for n in module.body if not isinstance(n, ast.FunctionDef) or n.name != '_error_diagnostic']
module.body = [n for n in module.body if not isinstance(n, ast.ImportFrom) or n.module != 'contextlib']
main = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
handler = next(n for n in ast.walk(main) if isinstance(n, ast.ExceptHandler) and n.name == 'error')
assert isinstance(handler.body[-3], ast.Try) and isinstance(handler.body[-2], ast.With)
assert handler.body[-3].body[0].targets[0].id == 'diagnostic'
del handler.body[-3:-1]
assert dump(module) == dump(ast.parse(old(path)))
path = 'works/src/git_harness/harnesses/pi/extension.ts'
source = now(path); original = old(path)
a = source.index('function helperDiagnostic('); b = source.index('function invoke(', a)
source = source[:a] + source[b:]
start = '        const failure = /^git-harness Pi helper unverified:'
finish = '      }\n      try { accept'
a = source.index(start); b = source.index(finish, a)
x = original.index(start); y = original.index(finish, x)
source = source[:a] + original[x:y] + source[b:]
line = next(s for s in source.splitlines(keepends=True) if s.startswith('      const diagnostic = error instanceof Error'))
source = source.replace(line, '')
warning = next(s for s in source.splitlines(keepends=True) if s.startswith('      warn("startup did not verify'))
old_warning = next(s for s in original.splitlines(keepends=True) if s.startswith('      warn("startup did not verify'))
source = source.replace(warning, old_warning)
assert source == original
path = 'works/tests/native/pi/controller.py'
module = ast.parse(now(path))
view = next(n for n in module.body if isinstance(n, ast.ClassDef) and n.name == 'View')
pump = next(n for n in view.body if isinstance(n, ast.FunctionDef) and n.name == 'pump')
start = next(i for i, n in enumerate(pump.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'fields' for t in n.targets))
assert len(pump.body) - start == 4
pump.body = pump.body[:start]
assert dump(module) == dump(ast.parse(old(path)))
changed = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--', 'works/src', 'works/scripts', '.github/workflows', 'works/tests/support', 'works/tests/native/pi/capsule.py', 'works/tests/native/test_pi.py'], cwd=ROOT).decode().splitlines()
assert changed == ['works/src/git_harness/harnesses/pi/extension.ts', 'works/src/git_harness/harnesses/pi/registration.py']
print(json.dumps({'result':'passed','base':BASE,'whole_python_execution_ast_restored':True,
    'whole_extension_bytes_restored':'only private error parser/validation/warning metadata removed',
    'whole_controller_execution_ast_restored':True,'all_other_guards_queries_clocks_stdio_success_protocol_budgets_unchanged':True,
    'private_stderr_change':'optional fixed six-integer diagnostic line; original first line/exit preserved',
    'public_runtime_interfaces_changed':False,'native_invocations':0},indent=2))
