import json,time
from types import SimpleNamespace,MethodType
from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
import pytest
from tests.native.claude import controller as c
options=['Use this MCP server','Use this and all future MCP servers in this project','Continue without using this MCP server']
text='\n'.join(['New MCP server found in this project: git-harness',*[(('❯ ' if i==2 else '')+s) for i,s in enumerate(options)]])
clock=[0.0];actions=[];screens=[]
def screen():
 n=len(screens)
 value='Accessing workspace: /generated Yes, I trust this folder' if n==0 else 'controlled transient startup frame' if n==1 else text
 screens.append('trust' if n==0 else 'transient' if n==1 else 'exact_managed_mcp_continue_selected')
 return {'text':value,'fields':['1','0','','2','9','120','40']}
case=SimpleNamespace(deadline=60,launch_started=0,target=SimpleNamespace(launch_directory=Path('/generated')),state={},screen=screen,keys=lambda *a:actions.append(a),remaining=lambda _:None,startup_pending=lambda:True)
case.wait_empty=MethodType(c.Scenario.wait_empty,case)
with pytest.MonkeyPatch.context() as patch:
 patch.setattr(c,'time',SimpleNamespace(monotonic=lambda:clock[0],sleep=lambda n:clock.__setitem__(0,clock[0]+n)))
 try:c.Scenario.onboard(case)
 except TimeoutError as error:result=type(error).__name__
 else:raise AssertionError('expected unhandled dialog timeout')
assert actions==[('confirm-generated-workspace-trust','Enter'),('select-this-managed-mcp-server','Up')]
assert screens[0:3]==['trust','transient','exact_managed_mcp_continue_selected']
print(json.dumps({'source':'1843bd3e','sequence':['normal_generated_trust','transient_startup_frame','exact_known_managed_mcp_continue_selected'],'result':result,'mcp_frames_seen_in_wait_empty':screens.count('exact_managed_mcp_continue_selected'),'mcp_actions':1,'native_invocations':0}))
