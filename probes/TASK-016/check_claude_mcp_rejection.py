"""Exact private fixture seed + real configuration merge, zero MCP/Native launch."""
import ast
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path.cwd()))
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.claude import channel_server,launch,supervisor
from git_harness.invocation import installed_invocation
from tests.native.claude import capsule,controller,import_capsule
from tests.support.workspace import Workspace

source=Path(capsule.__file__).read_bytes();tree=ast.parse(source)
call=next(n for n in ast.walk(tree) if isinstance(n,ast.Call) and ast.unparse(n.func)=="project.joinpath('settings.json').write_text")
seed=ast.literal_eval(call.args[0].args[0]);assert seed['disabledMcpjsonServers']==['git-harness']
import_source=Path(import_capsule.__file__).read_bytes();import_tree=ast.parse(import_source)
import_call=next(n for n in ast.walk(import_tree) if isinstance(n,ast.Call) and ast.unparse(n.func)=="project.joinpath('settings.json').write_text")
assert ast.literal_eval(import_call.args[0].args[0])==seed
assert 'enabledMcpjsonServers' not in seed and 'enableAllProjectMcpServers' not in seed
calls=[];original=subprocess.Popen
def popen(argv,*args,**kwargs):
    assert Path(argv[0]).samefile(sys.executable)
    assert not any('claude.channel_server' in str(value) for value in argv)
    calls.append(True);return original(argv,*args,**kwargs)
with tempfile.TemporaryDirectory(prefix='task016-mcp-rejection-',dir='/tmp') as temporary:
    workspace=Workspace(Path(temporary));project=workspace.work/'.claude';project.mkdir();path=project/'settings.json';path.write_text(json.dumps(seed))
    request=ConfigureRequest(workspace.work,workspace.work,workspace.environment,installed_invocation())
    helper_before=launch.helper_argv(workspace.work/'agent.json',workspace.work,'/synthetic/never-executed/claude','11111111-1111-4111-8111-111111111111','new')
    mcp=Mock(side_effect=AssertionError('no MCP startup'));native=Mock(side_effect=AssertionError('no Native startup'))
    with patch.object(subprocess,'Popen',popen),patch.object(channel_server,'main',mcp),patch.object(supervisor,'supervise',native):
        capsule.configure_owned_hooks(request)
        assert not (workspace.work/'.mcp.json').exists()
        data=json.loads(path.read_text());assert data['disabledMcpjsonServers']==['git-harness'] and data['env']==seed['env']
        assert data['hooks']['SessionStart'][0]==seed['hooks']['SessionStart'][0]
        HARNESSES['claude'].configure(request);before=(workspace.work/'.mcp.json').read_bytes()
        data=json.loads(path.read_text());del data['disabledMcpjsonServers'];path.write_text(json.dumps(data));HARNESSES['claude'].configure(request)
        assert (workspace.work/'.mcp.json').read_bytes()==before
        data=json.loads(path.read_text());data['disabledMcpjsonServers']=['git-harness'];path.write_text(json.dumps(data));HARNESSES['claude'].configure(request)
        assert (workspace.work/'.mcp.json').read_bytes()==before and json.loads(path.read_text())['disabledMcpjsonServers']==['git-harness']
        mcp.assert_not_called();native.assert_not_called()
    helper_after=launch.helper_argv(workspace.work/'agent.json',workspace.work,'/synthetic/never-executed/claude','11111111-1111-4111-8111-111111111111','new')
    assert helper_before==helper_after and len(helper_after)==13
rows=json.loads(Path('../probes/TASK-016/hosted-main39/macos-native-acceptance-all-1--macos-native-acceptance-claude.json').read_text())['failure_facts'][0]['observation']['mcp_consent_region']
try:controller.managed_mcp_selection('\n'.join(rows))
except RuntimeError:rejected=True
else:rejected=False
assert rejected
valid='New MCP server found in this project: git-harness\n'+ '\n'.join(('❯ ' if i==2 else '')+text for i,text in enumerate(controller._MANAGED_MCP_OPTIONS))
assert controller.managed_mcp_selection(valid)==2
print(json.dumps({'fixture_seed_capsule_sha256':hashlib.sha256(source).hexdigest(),'fixture_seed_import_capsule_sha256':hashlib.sha256(import_source).hexdigest(),'persisted_rejection_only':['git-harness'],'source_seed_is_same_for_ordinary_import_and_both_OS':True,'owned_hook_and_public_configuration_preserve_rejection_and_unrelated_entries':True,'guarded_MCP_entry_bytes_unchanged_by_setting':True,'helper_original_13_argv_unchanged':True,'Python_validation_children':len(calls),'MCP_starts':0,'Native_starts':0,'strict_retained_bad_menu_rejected':True,'strict_valid_three_option_menu_selected_index':2,'official_semantics_source':'https://code.claude.com/docs/en/settings-reference#disabledmcpjsonservers','qualification':'Configuration/source/ordinary parser counter only; no Native execution or claim that current failed CI used the setting. Warning output, Native fd2 and launch code are unchanged by source controls.'},indent=2))
