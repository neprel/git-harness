"""Literal Python controlling-PTY/observer comparison. No harness client or inference."""
import errno
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import time

import psutil

from git_harness.processes import ProcessIdentity
from git_harness.session import NativeSession, RuntimeOwner
from git_harness.tmux import TmuxTransport

master, slave = os.openpty()
tty = os.ttyname(slave)
script = '''import fcntl,json,os,termios,time
fcntl.ioctl(0,termios.TIOCSCTTY,0)
print(json.dumps({'inside_tcgetpgrp':os.tcgetpgrp(0),'inside_pgrp':os.getpgrp()}),flush=True)
time.sleep(20)
'''
child = subprocess.Popen([sys.executable, '-I', '-B', '-c', script], stdin=slave, stdout=slave,
                         stderr=slave, start_new_session=True, close_fds=True)
os.close(slave)
report = {'native_harness_invocations':0,'literal_python_children':1,'tty':tty}
try:
    ready,_,_=select.select([master],[],[],3)
    assert ready,'literal child did not acquire its own controlling terminal'
    raw=os.read(master,4096)
    inside=json.loads(raw.decode().strip())
    process=psutil.Process(child.pid)
    birth=process.create_time()
    native=NativeSession('fixture','literal',Path.cwd(),owner=RuntimeOwner('fixture',ProcessIdentity(child.pid,birth),'literal-owned'))
    report.update(inside=inside,child_pid=child.pid,child_birth=birth,
                  child_terminal=process.terminal(),observer_terminal=psutil.Process().terminal(),
                  child_pgrp=os.getpgid(child.pid))
    descriptor=os.open(tty,os.O_RDONLY|os.O_NOCTTY)
    try:
        try:report['observer_tcgetpgrp']=os.tcgetpgrp(descriptor)
        except OSError as error:report['observer_tcgetpgrp_error']={'errno':error.errno,'name':errno.errorcode.get(error.errno)}
    finally:os.close(descriptor)
    fields=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()
    report['proc_stat']={'pgrp':int(fields[2]),'session':int(fields[3]),'tty_nr':int(fields[4]),'tpgid':int(fields[5]),'start_ticks':fields[19]}
    report['actual_common_foreground']=TmuxTransport()._foreground(native,child.pid,tty)
    assert inside['inside_tcgetpgrp']==inside['inside_pgrp']==child.pid
    assert report['child_terminal']==tty
    assert report['proc_stat']['pgrp']==report['proc_stat']['tpgid']==child.pid
    report['result']='observed_not_native_acceptance'
finally:
    if child.poll() is None:child.terminate()
    child.wait(timeout=3)
    os.close(master)
    report['literal_child_reaped']=child.poll() is not None
print(json.dumps(report,indent=2))
