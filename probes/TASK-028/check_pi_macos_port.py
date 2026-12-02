"""Whole-source scope/old Linux restoration; from works/, no Native execution."""
import ast
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = '11878ce1'


def old(path):
    return subprocess.check_output(['git', 'show', BASE + ':' + path], cwd=ROOT).decode()


def now(path):
    return (ROOT / path).read_text()


def tree(value):
    return ast.parse(value)


def dump(value):
    return ast.dump(value, include_attributes=False)


native_path = 'works/src/git_harness/harnesses/pi/native.py'
source = now(native_path).replace('MAC_NODE_SHA256 = "8dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133"\n', '')
source = source.replace('return (platform.system(), platform.machine()) in {("Linux", "aarch64"), ("Darwin", "x86_64")}', 'return platform.system() == "Linux" and platform.machine() == "aarch64"')
source = source.replace('''    node_sha256 = (
        MAC_NODE_SHA256
        if (platform.system(), platform.machine()) == ("Darwin", "x86_64")
        else NODE_SHA256
    )
''', '').replace(' != node_sha256:', ' != NODE_SHA256:')
source = source.replace('Pi native parent requires Linux ARM or macOS Intel', 'Pi native parent is verified on Linux ARM only')
assert dump(tree(source)) == dump(tree(old(native_path)))
extension_path = 'works/src/git_harness/harnesses/pi/extension.ts'
source = now(extension_path).replace('''  if (!((process.platform === "linux" && process.arch === "arm64") ||
        (process.platform === "darwin" && process.arch === "x64")) || VERSION !== "0.80.6")
    throw Error("git-harness Pi requires the pinned Linux ARM or macOS Intel 0.80.6 build")''', '''  if (process.platform !== "linux" || process.arch !== "arm64" || VERSION !== "0.80.6")
    throw Error("git-harness Pi requires the verified Linux ARM 0.80.6 build")''')
assert source == old(extension_path)
provision_path = 'works/scripts/provision_native.py'
module = tree(now(provision_path))
new_condition = tree('sys.platform == "darwin" and (args.client == "all" or client == "pi")').body[0].value
mac = next(n for n in ast.walk(module) if isinstance(n, ast.If) and dump(n.test) == dump(new_condition))
mac.test = tree('args.client == "all" and sys.platform == "darwin"').body[0].value
addon_if = next(n for n in mac.body if isinstance(n, ast.If))
assert isinstance(addon_if.test, ast.Compare) and addon_if.orelse
addon_if.orelse = []
assert dump(module) == dump(tree(old(provision_path)))
capsule_path = 'works/tests/native/pi/capsule.py'
source = now(capsule_path).replace('from tests.support.acceptance import pi_timing\n', '')
source = source.replace('    mac = sys.platform == "darwin" and platform.machine() == "x86_64"\n', '').replace('    assert mac or (', '    assert (')
source = source.replace('Pi native acceptance requires private Linux ARM Docker or macOS Intel before client lookup', 'Pi native acceptance requires private Linux ARM Docker before client lookup')
source = source.replace('''        assert record["version"] == "0.80.6"
        assert record["architecture"] == ("x86_64" if mac else "aarch64")''', '        assert record["version"] == "0.80.6" and record["architecture"] == "aarch64"')
source = source.replace('record["optional_darwin_addon" if mac else "optional_arm_addon"]', 'record["optional_arm_addon"]')
source = source.replace('''        assert digest(Path(addon["path"])) == addon["sha256"]
        if mac:
            assert addon["mach_o_cpu"] == 0x01000007
        else:
            assert addon["elf_machine"] == 183''', '        assert digest(Path(addon["path"])) == addon["sha256"] and addon["elf_machine"] == 183')
source = source.replace('Workspace(workspace_root.resolve())', 'Workspace(workspace_root)').replace('timeout=pi_timing()["capsule"]', 'timeout=150')


class Unwrap(ast.NodeTransformer):
    count = 0

    def visit_If(self, node):
        if isinstance(node.test, ast.UnaryOp) and isinstance(node.test.op, ast.Not) and isinstance(node.test.operand, ast.Name) and node.test.operand.id == 'mac':
            self.count += 1
            return node.body
        return self.generic_visit(node)


unwrap = Unwrap()
assert dump(unwrap.visit(tree(source))) == dump(tree(old(capsule_path))) and unwrap.count == 1
entry_path = 'works/tests/native/test_pi.py'
source = now(entry_path).replace('Linux ARM/macOS Intel', 'Linux ARM').replace('Path(directory).resolve()', 'Path(directory)')
assert dump(tree(source)) == dump(tree(old(entry_path)))
helper_path = 'works/tests/support/acceptance.py'
module = tree(now(helper_path))
module.body = [n for n in module.body if not isinstance(n, ast.FunctionDef) or n.name != 'pi_timing']
assert dump(module) == dump(tree(old(helper_path)))
runner_path = 'works/scripts/run_native.py'
condition = tree('not args.isolation_only and args.client == "pi" and args.suite in {"acceptance", "adapter"}').body[0].value


class Remove(ast.NodeTransformer):
    count = 0

    def visit_If(self, node):
        if dump(node.test) == dump(condition):
            self.count += 1
            return None
        return self.generic_visit(node)


remove = Remove()
assert dump(remove.visit(tree(now(runner_path)))) == dump(tree(old(runner_path))) and remove.count == 1
workflow_path = '.github/workflows/_native-acceptance.yml'
before = json.loads(old(workflow_path)); after = json.loads(now(workflow_path))
mac_before = before['jobs'].pop('macos-opencode'); mac_after = after['jobs'].pop('macos-pi')
assert before == after
expected = json.loads(json.dumps(mac_before).replace('macos-opencode', 'macos-pi').replace('macOS OpenCode existing acceptance cases', 'macOS Pi existing acceptance case').replace('Prepare existing renderer and pinned OpenCode', 'Prepare existing renderer and pinned Pi').replace('--client opencode', '--client pi').replace('Run the four existing OpenCode cases under private macOS confinement', 'Run the existing Pi case under private macOS confinement'))
assert mac_after == expected
unchanged = ['works/tests/native/pi/controller.py', 'works/src/git_harness/harnesses/pi/protocol.py', 'works/tests/support/native_isolation.py', '.github/workflows/ci.yml', '.github/workflows/release.yml']
for path in unchanged:
    assert now(path) == old(path)
print(json.dumps({'result':'passed','base':BASE,'whole_native_ast_restored':True,'whole_extension_bytes_restored':True,
    'whole_provision_ast_restored':True,'whole_capsule_functional_ast_restored':True,
    'whole_entry_helper_runner_ast_restored':True,'workflow_only_selected_mac_fields':True,
    'unchanged':unchanged,'native_invocations':0},indent=2))
