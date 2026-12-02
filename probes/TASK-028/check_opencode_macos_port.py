"""Source-only delta checks; run from works/, no native executable is invoked."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

BASE = '90245489'
ROOT = Path(__file__).resolve().parents[2]
PACKAGE = 'works/src/git_harness/harnesses/opencode/'


def old(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT).decode()


def current(path):
    return (ROOT / path).read_text()


def tree(value):
    return ast.dump(ast.parse(value), include_attributes=False)


adapter = current(PACKAGE + 'adapter.py')
helper = '''def supported_platform() -> bool:
    return sys.platform == "linux" or (sys.platform == "darwin" and platform.machine() == "x86_64")


'''
assert helper in adapter
restored = adapter.replace('import platform\n', '').replace(helper, '')
restored = restored.replace('supported_platform()', 'sys.platform == "linux"')
assert tree(restored) == tree(old(PACKAGE + 'adapter.py'))
registration = current(PACKAGE + 'registration.py')
restored = registration.replace('Adapter, supported_platform', 'Adapter')
restored = restored.replace('not supported_platform()', 'sys.platform != "linux"')
assert tree(restored) == tree(old(PACKAGE + 'registration.py'))
plugin = current(PACKAGE + 'plugin.ts')
new_guard = '''    if (
      !(process.platform === "linux" || (process.platform === "darwin" && process.arch === "x64")) ||
      context.app.version !== "2.0.23" || !context.location
    )'''
assert new_guard in plugin
restored = plugin.replace(new_guard, '    if (process.platform !== "linux" || context.app.version !== "2.0.23" || !context.location)')
restored = restored.replace('Linux or macOS Intel OpenCode', 'Linux OpenCode')
assert restored == old(PACKAGE + 'plugin.ts')
fixture_path = 'works/tests/native/test_opencode.py'
fixture = current(fixture_path)
restored = fixture.replace('Path(directory).resolve()', 'Path(directory)')
restored = restored.replace('            if sys.platform == "linux":\n                assert "127.0.0.1" in (out / "native.trace").read_text()', '            assert "127.0.0.1" in (out / "native.trace").read_text()')
assert tree(restored) == tree(old(fixture_path))
# Entire existing functional controllers/fixtures and shared isolation are unchanged.
paths = sorted((ROOT / 'works/tests/native/opencode').glob('*'))
paths += [ROOT / 'works/tests/support/native_isolation.py', ROOT / 'works/tests/support/acceptance.py']
unchanged = {}
for path in paths:
    if not path.is_file():
        continue
    relative = path.relative_to(ROOT).as_posix()
    data = path.read_bytes()
    assert data == old(relative).encode()
    unchanged[relative] = hashlib.sha256(data).hexdigest()
print(json.dumps({'result':'passed', 'base':BASE, 'adapter_linux_ast_restored':True,
    'registration_ast_restored':True, 'plugin_bytes_restored':True,
    'functional_wrapper_ast_restored':True, 'unchanged_sha256':unchanged,
    'native_invocations':0}, indent=2))
