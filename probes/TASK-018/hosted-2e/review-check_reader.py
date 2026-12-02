"""One isolated actual Python PTY control, no Native clients or model requests."""
import json
import subprocess
from pathlib import Path

probe = Path.cwd().parent / "probes/TASK-018/hosted-2e"
image = json.loads((probe / "reader-image.json").read_text())["image"]
program = '''import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,'/opt/reader')
from reader_observer import counts
result=subprocess.run(['/opt/reader/reader-strace','-f','-qq','-v','-e','trace=connect,sendto,sendmsg,sendmmsg','-s','0','-o','/tmp/reader-control.trace','--',sys.executable,'-I','-B','/opt/reader/reader_control_inner.py'],capture_output=True,timeout=8)
assert result.returncode==0,result.stderr
meta=json.loads(Path('/tmp/reader-control-meta.json').read_text())
rows=counts(Path('/tmp/reader-control.trace').read_text(),meta['snapshots'],meta['start_ns'],meta['end_ns'])
reads=[r for r in rows if r['pid']==meta['child'] and r['operation']=='readv']
writes=[r for r in rows if r['pid']==meta['parent'] and r['operation']=='write']
assert len(reads)==1 and reads[0]['fd']!=0 and reads[0]['bytes']==1, rows
assert len(writes)==1 and writes[0]['bytes']==1, (rows,meta)
sample={'processes':[{'pid':123,'role':'synthetic','threads':[123],'tty_fds':[4],'master_fds':[]}]}
split='123 1.000000 read(0x4, 0xffff, 0x1 <unfinished ...>\\n123 1.100000 <... read resumed>) = 0x1\\n'
assert counts(split,[sample],10**9,2*10**9)[0]['bytes']==1
assert counts(split,[sample],2*10**9,3*10**9)==[]
negative='123 1.100000 read(0x5, 0xffff, 0x1) = 0x1\\n124 1.100000 read(0x4, 0xffff, 0x1) = 0x1\\n123 1.100000 read(0x4, 0xffff, 0x1) = 0\\n'
assert counts(negative,[sample],10**9,2*10**9)==[]
print(json.dumps({'native_invocations':0,'actual_private_pty':True,'duplicate_readv_calls':1,'duplicate_readv_bytes':1,'master_write_calls':1,'master_write_bytes':1,'fd0_only_would_miss':True,'split_and_negative_controls':True,'raw_buffers_exported':False}))
'''
container = subprocess.check_output(["docker", "create", "--network", "none", "--cap-drop", "ALL", "--cap-add", "SYS_PTRACE", "--entrypoint", "/workspace/works/.venv/bin/python", image, "-I", "-B", "-c", program], text=True).strip()
try:
    result = subprocess.run(["docker", "start", "--attach", container], capture_output=True, text=True, timeout=15)
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)
finally:
    subprocess.run(["docker", "rm", "--force", container], capture_output=True, check=True)
    absent = subprocess.run(["docker", "inspect", container], capture_output=True, text=True)
    assert absent.returncode == 1 and "no such object" in absent.stderr.lower()
record["container_absence_verified"] = True
Path("/tmp/review-reader-control.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record))
