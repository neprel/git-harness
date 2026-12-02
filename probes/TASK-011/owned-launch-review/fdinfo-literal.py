
import fcntl,json,os,pathlib,subprocess,sys,tempfile
with tempfile.TemporaryDirectory(prefix='task011-fdinfo-') as value:
 root=pathlib.Path(value);coord=root/'.coordination.lock';sid=root/'sid.lock';coord.touch()
 childcode="""import fcntl,json,os,sys,threading
f=open(sys.argv[1],'w+'); release=threading.Event()
def worker():
 fcntl.flock(f,fcntl.LOCK_EX); print(json.dumps({'pid':os.getpid(),'fd':f.fileno(),'tid':threading.get_native_id()}),flush=True);release.wait();fcntl.flock(f,fcntl.LOCK_UN)
t=threading.Thread(target=worker);t.start();sys.stdin.readline();release.set();t.join();print('unlocked',flush=True);sys.stdin.readline()
"""
 child=subprocess.Popen([sys.executable,'-c',childcode,str(sid)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 try:
  state=json.loads(child.stdout.readline())
  with coord.open('rb') as c:
   fcntl.flock(c,fcntl.LOCK_EX|fcntl.LOCK_NB)
   with sid.open('rb') as s:
    st=os.fstat(s.fileno()); raw=pathlib.Path(f"/proc/{state['pid']}/fdinfo/{state['fd']}").read_text()
    locks=[x for x in raw.splitlines() if x.startswith('lock:')]
    assert len(locks)==1
    fields=locks[0].split();assert fields[2:5]==['FLOCK','ADVISORY','WRITE'];assert int(fields[5])==state['pid'];assert fields[7:]==['0','EOF']
    major,minor,inode=fields[6].split(':');assert (int(major,16),int(minor,16),int(inode))==(os.major(st.st_dev),os.minor(st.st_dev),st.st_ino)
    try:fcntl.flock(s,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:pass
    else:raise AssertionError('SID unexpectedly unlocked')
    child.stdin.write('unlock\n');child.stdin.flush();assert child.stdout.readline().strip()=='unlocked'
    after=pathlib.Path(f"/proc/{state['pid']}/fdinfo/{state['fd']}").read_text();assert not any(x.startswith('lock:') for x in after.splitlines())
    print(json.dumps({'result':'passed','native_invocations':0,'candidate':state,'lock_record':locks[0],'same_device_inode':True,'unlocked_record_absent':True,'only_known_child_fdinfo_read':True}))
 finally:
  child.stdin.write('exit\n');child.stdin.flush();child.wait(timeout=3)
