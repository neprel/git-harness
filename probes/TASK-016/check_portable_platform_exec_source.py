"""Only approved-platform test expectations and kernel-backed Python exec observation."""
import ast
import copy
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

ROOT=Path.cwd().parent;BASE='51cfa94fe65944b0104d8a27ed62d52458ef03a1'
def source(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def verify(path,replacements):
    text=source(path).decode()
    for old,new in replacements:
        assert text.count(old)==1,(path,old)
        text=text.replace(old,new)
    assert ast.dump(ast.parse(text),include_attributes=False)==ast.dump(ast.parse((ROOT/path).read_text()),include_attributes=False),path

verify('works/tests/integration/test_interfaces.py',[
('    if name == "opencode" and sys.platform == "linux":','    mac_intel = sys.platform == "darwin" and platform.machine() == "x86_64"\n    opencode_supported = sys.platform == "linux" or mac_intel\n    pi_supported = (sys.platform == "linux" and platform.machine() == "aarch64") or mac_intel\n    if name == "opencode" and opencode_supported:'),
('    elif name == "pi" and sys.platform == "linux" and platform.machine() == "aarch64":','    elif name == "pi" and pi_supported:'),
('            and sys.platform == "linux"','            and opencode_supported')])
verify('works/tests/integration/test_pi_public.py',[('        platform.system() == "Linux" and platform.machine() == "aarch64"','        (platform.system(), platform.machine()) in {("Linux", "aarch64"), ("Darwin", "x86_64")}')])
verify('works/tests/unit/test_activation.py',[('import json\n','import json\nimport platform\n'),('        {"opencode"} if sys.platform == "linux" else set()','        {"opencode"}\n        if sys.platform == "linux" or (sys.platform == "darwin" and platform.machine() == "x86_64")\n        else set()')])
for path,expr in [('works/tests/unit/test_antigravity_history.py','HARNESSES["antigravity"].capabilities.supported'),('works/tests/unit/test_antigravity_write.py','Adapter().capabilities.supported')]:
    verify(path,[('import sqlite3\n','import platform\nimport sqlite3\nimport sys\n'),('    assert Capability.WRITE_HISTORY not in '+expr,'    assert (Capability.WRITE_HISTORY in '+expr+') is (\n        (sys.platform.startswith("linux") and platform.machine() in {"aarch64", "arm64"})\n        or (sys.platform == "darwin" and platform.machine() == "x86_64")\n    )')])
verify('works/tests/unit/test_claude_channel_failure_capture.py',[('import subprocess\n','import subprocess\nimport sys\n'),('        assert process.cmdline() == [expected["command"], *expected["args"]]','        assert process.cmdline()[1:] == expected["args"]\n        assert Path(process.exe()).samefile(psutil.Process().exe())\n        assert Path(expected["command"]).samefile(sys.executable)')])
checks={'whole_six_test_modules_match_only_explicit_approved_platform_expectations_and_Python_exec_identity_checks':True,'common_functional_assertions_requests_history_prefixes_and_negative_flows_unchanged':True,'PID_birth_parent_initialized_stdio_cwd_environment_postready_failure_and_capture_oracles_unchanged':True}
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert set(paths)=={'works/tests/integration/test_interfaces.py','works/tests/integration/test_pi_public.py','works/tests/unit/test_activation.py','works/tests/unit/test_antigravity_history.py','works/tests/unit/test_antigravity_write.py','works/tests/unit/test_claude_channel_failure_capture.py'},paths
checks['all_runtime_native_fixtures_guards_callbacks_queries_inputs_pins_provider_protocol_wire_deadlines_workflows_specs_deps_exact']=True
# Existing platform policy source, executed as pure predicates only; no imports.
rows=[]
for system,machine in [('linux','x86_64'),('linux','aarch64'),('linux','arm64'),('darwin','x86_64'),('darwin','arm64'),('win32','AMD64')]:
    namespace={'sys':SimpleNamespace(platform=system),'platform':SimpleNamespace(system=lambda s=system:{'linux':'Linux','darwin':'Darwin','win32':'Windows'}[s],machine=lambda m=machine:m)}
    fn=next(n for n in ast.parse(source('works/src/git_harness/harnesses/opencode/adapter.py')).body if isinstance(n,ast.FunctionDef) and n.name=='supported_platform');exec(compile(ast.Module(body=[copy.deepcopy(fn)],type_ignores=[]),'source-OpenCode-platform','exec'),namespace);oc=namespace['supported_platform']()
    fn=next(n for n in ast.parse(source('works/src/git_harness/harnesses/pi/native.py')).body if isinstance(n,ast.FunctionDef) and n.name=='supported_platform');exec(compile(ast.Module(body=[copy.deepcopy(fn)],type_ignores=[]),'source-Pi-platform','exec'),namespace);pi=namespace['supported_platform']()
    nodes=[n for n in ast.parse(source('works/src/git_harness/harnesses/antigravity/native.py')).body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in {'MAC_INTEL','SUPPORTED'}];assert len(nodes)==2;exec(compile(ast.Module(body=copy.deepcopy(nodes),type_ignores=[]),'source-Agy-platform','exec'),namespace);agy=namespace['SUPPORTED']
    expected={'opencode':system=='linux' or (system,machine)==('darwin','x86_64'),'pi':(system,machine) in {('linux','aarch64'),('darwin','x86_64')},'antigravity':system=='linux' and machine in {'aarch64','arm64'} or (system,machine)==('darwin','x86_64')}
    assert {'opencode':oc,'pi':pi,'antigravity':agy}==expected
    rows.append({'system':system,'machine':machine,'unchanged_source_gates':expected})
checks['existing_source_platform_gates_match_explicit_supported_and_unsupported_pairs_18_pure_predicates']=True
print(json.dumps({'baseline':BASE,'checks':checks,'platform_rows':rows,'Native_invocations':0,'qualification':'Pure existing source gates and fake test expectations, not execution on modeled kernels or a broadened native support claim.'},indent=2))
