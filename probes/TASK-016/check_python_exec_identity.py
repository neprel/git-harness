"""Ordinary Python argv0 aliases do not replace kernel-executable or exact-tail proof."""
import json
import os
import selectors
import subprocess
import sys
from pathlib import Path

import psutil

ACTOR="import sys;print('READY',flush=True);sys.stdin.readline()"
rows=[]
for mode in ('nominal','rewritten-argv0','different-tail','foreign-executable'):
    expected=['-I','-B','-c',ACTOR]
    if mode=='foreign-executable':
        expected=[];argv=[sys.executable];executable='/bin/cat'
    else:
        argv=[sys.executable if mode!='rewritten-argv0' else str(Path(psutil.Process().exe()).resolve()),*expected]
        if mode=='different-tail':argv.append('changed-guard-tail')
        executable=sys.executable
    child=subprocess.Popen(argv,executable=executable,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    process=psutil.Process(child.pid);birth=process.create_time()
    try:
        if mode=='foreign-executable':
            child.stdin.write(b'READY\n');child.stdin.flush()
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout,selectors.EVENT_READ);assert selector.select(3)
        assert child.stdout.readline()==b'READY\n'
        actual=process.cmdline();same_exe=Path(process.exe()).samefile(psutil.Process().exe());same_tail=actual[1:]==expected
        same_identity=process.pid==child.pid and process.create_time()==birth and process.ppid()==os.getpid()
        nominal_same=actual==[sys.executable,*expected]
        assert same_identity
        assert (same_exe and same_tail) is (mode in {'nominal','rewritten-argv0'})
        if mode=='rewritten-argv0':assert not nominal_same
        if mode=='foreign-executable':assert nominal_same and not same_exe
        child.stdin.write(b'\n');child.stdin.flush();child.stdin.close();child.wait(timeout=3)
        assert child.returncode==0 and child.stderr.read()==b''
        rows.append({'mode':mode,'same_PID_birth_parent':same_identity,'old_full_argv_equality':nominal_same,'same_kernel_executable_as_parent':same_exe,'exact_tail':same_tail,'accepted_identity_and_tail':same_exe and same_tail,'normal_exit_zero':True})
    finally:
        if child.poll() is None:child.kill();child.wait(timeout=3)
        for stream in (child.stdin,child.stdout,child.stderr):stream.close()
print(json.dumps({'observations':rows,'Native_invocations':0,'qualification':'Ordinary Python/cat counter, not CPython framework launcher or Native support replay; original CI demonstrates framework argv0 difference, exact current fixture verifies remaining protocol/stdio checks separately.'},indent=2))
