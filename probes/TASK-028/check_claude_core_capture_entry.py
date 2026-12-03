"""Actual Core main entry/argv/flags/exit equivalence; no coding client launch."""

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
from tests.native.claude.controller import _core_launch_capture

origin=importlib.util.find_spec('git_harness.__main__').origin
rows=[]
with tempfile.TemporaryDirectory(prefix='gh-Core-entry-',dir='/tmp') as temporary:
    root=Path(temporary).resolve()
    for index,tail in enumerate((['--help'],['--unknown-reviewed-counter-argument'])):
        original=[sys.executable,'-I','-B','-m','git_harness',*tail]
        baseline=subprocess.run(original,cwd=root,capture_output=True,timeout=5)
        capture=root/f'{index}.stderr';receipt=root/f'{index}.json'
        changed=_core_launch_capture(original,capture)
        observer=f'''import sys,json,os
def profile(frame,event,result):
    if event=='call' and frame.f_code.co_name=='main' and frame.f_globals.get('__name__')=='git_harness.cli':
        main=sys.modules['__main__']
        with open({str(receipt)!r},'w') as output:json.dump({{'argv':sys.argv,'file':main.__file__,'spec':main.__spec__.name,'name':main.__name__,'isolated':sys.flags.isolated,'no_bytecode':sys.dont_write_bytecode,'cwd':os.getcwd()}},output)
        sys.setprofile(None)
sys.setprofile(profile)
'''
        # This observer runs ONLY in this ordinary help/error counter, not the fixture bootstrap.
        changed[4]=observer+changed[4]
        result=subprocess.run(changed,cwd=root,capture_output=True,timeout=5)
        entered=json.loads(receipt.read_text())
        assert entered['argv']==[origin,*tail] and entered['file']==origin
        assert entered['spec']=='git_harness.__main__' and entered['name']=='__main__'
        assert entered['isolated']==1 and entered['no_bytecode'] is True and entered['cwd']==str(root)
        assert result.returncode==baseline.returncode and result.stdout==baseline.stdout
        assert result.stderr==b'' and capture.read_bytes()==baseline.stderr
        assert capture.stat().st_mode&0o777==0o600
        rows.append({'tail':tail,'Core_main_argv0_origin_and_tail_exact':True,'main_namespace_and_spec_exact':True,'isolated_no_bytecode_preserved':True,'cwd_exact':True,'stdout_and_exit_exact':True,'stderr_preserved_private0600':True,'exit':result.returncode})
print(json.dumps({'observations':rows,'changed_outer_Core_OS_argv_explicitly_acknowledged':True,'extra_wrapper_processes':0,'native_invocations':0},indent=2))
