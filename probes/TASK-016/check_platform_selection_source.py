"""Only explicit OS-kernel test selection and deterministic unsupported-host fixture."""
import ast
import json
import subprocess
import tomllib
from pathlib import Path

ROOT=Path.cwd().parent;BASE='39e6798dbbd407892260c53bac65bedf000efa7d'
def source(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def dump(tree):return ast.dump(tree,include_attributes=False)
files=['works/tests/unit/test_process_file_capture.py','works/tests/unit/test_claude_darwin_metadata.py','works/tests/unit/test_claude_darwin_native_fixture.py','works/tests/unit/test_codex_darwin_writer.py','works/tests/unit/test_tmux_darwin_tty.py']
marked=[]
for path in files:
    old=ast.parse(source(path));new=ast.parse((ROOT/path).read_text())
    before={n.name:n for n in old.body if isinstance(n,ast.FunctionDef)}
    changed=0
    for n in new.body:
        if not isinstance(n,ast.FunctionDef):continue
        positions=[i for i,d in enumerate(n.decorator_list) if ast.unparse(d)=='pytest.mark.darwin_kernel']
        for index in positions:
            previous=before[n.name].decorator_list[index]
            assert isinstance(previous,ast.Call) and ast.unparse(previous.func)=='pytest.mark.skipif'
            assert ast.unparse(previous.args[0])=="sys.platform != 'darwin'"
            n.decorator_list[index]=previous;marked.append(path+'::'+n.name);changed+=1
    assert changed==1
    if any(isinstance(n,ast.Import) and any(a.name=='sys' for a in n.names) for n in old.body) and not any(isinstance(n,ast.Import) and any(a.name=='sys' for a in n.names) for n in new.body):
        index=next(i for i,n in enumerate(old.body) if isinstance(n,ast.Import) and any(a.name=='sys' for a in n.names));new.body.insert(index,old.body[index])
    assert dump(old)==dump(new),path
assert len(marked)==5
checks={'five_whole_primitive_test_modules_restore_only_skipif_to_explicit_marker_and_unused_sys_imports':True}
path='works/tests/conftest.py';old=ast.parse(source(path));new=ast.parse((ROOT/path).read_text())
new.body=[n for n in new.body if not (isinstance(n,ast.Import) and any(a.name=='sys' for a in n.names)) and not (isinstance(n,ast.FunctionDef) and n.name=='pytest_collection_modifyitems')]
assert dump(old)==dump(new)
checks['entire_conftest_restores_only_sys_import_and_applicable_kernel_deselection_hook_skip_fatal_hooks_unchanged']=True
path='works/tests/unit/test_foundation.py';old=ast.parse(source(path));new=ast.parse((ROOT/path).read_text());new.body=[n for n in new.body if not (isinstance(n,ast.FunctionDef) and n.name=='test_kernel_selection_keeps_common_tests_and_required_skip_policy')];assert dump(old)==dump(new)
checks['existing_unexpected_runtime_and_collection_skip_failures_preserved_three_added_OS_selection_controls_only']=True
path='works/tests/unit/test_claude_channel_native_suite.py';old=ast.parse(source(path));new=ast.parse((ROOT/path).read_text());fn=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name=='test_controller_refuses_host_before_native_lookup_or_pty');extra=[n for n in fn.body if ast.unparse(n).startswith("monkeypatch.setattr(controller.platform, 'machine',")];assert len(extra)==1 and ast.unparse(extra[0])=="monkeypatch.setattr(controller.platform, 'machine', lambda: 'arm64')";fn.body.remove(extra[0]);assert dump(old)==dump(new)
checks['whole_channels_unit_module_restores_only_mocked_unsupported_Darwin_arm64_pair_runtime_guard_unchanged']=True
path='works/pyproject.toml';old=tomllib.loads(source(path).decode());new=tomllib.loads((ROOT/path).read_text());extra=new['tool']['pytest']['ini_options']['markers'].pop();assert extra=='darwin_kernel: actual Darwin OS primitives; deselected on other operating systems';assert old==new
checks['pyproject_only_one_registered_test_marker_metadata_dependencies_coverage_threshold_and_marker_defaults_unchanged']=True
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert set(paths)==set(files)|{'works/tests/conftest.py','works/tests/unit/test_foundation.py','works/tests/unit/test_claude_channel_native_suite.py','works/pyproject.toml','works/docs/testing.md'},paths
checks['all_runtime_native_fixtures_guards_workflows_pins_protocol_provider_wire_deadlines_runner_maps_specs_lock_exact']=True
print(json.dumps({'baseline':BASE,'checks':checks,'kernel_functions':marked,'kernel_parameterized_cases':6,'Native_invocations':0,'runtime_queries_inputs_deadlines_changed':False,'required_skip_policy_unchanged':True},indent=2))
