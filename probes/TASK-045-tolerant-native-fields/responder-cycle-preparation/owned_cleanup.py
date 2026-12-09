import os,json,signal,select,runpy,psutil,hashlib
from pathlib import Path
parent,controller=psutil.Process(10),psutil.Process(23)
assert parent.create_time()==1796781762.34 and controller.create_time()==1796781763.65
assert parent.cmdline()[1:3]==['scripts/run_native.py','--inside'] and 10 in [q.pid for q in controller.parents()]
a=controller.cmdline();i=a.index('/workspace/works/tests/native/cycle_controller.py');root,out,manifest=map(Path,a[i+1:i+4]);assert str(root)=='/tmp/gh-cycle-_iy3fke1/native'
tracer=controller.parent();ta=tracer.cmdline();assert ta[0]=='/usr/bin/strace';trace=Path(ta[ta.index('-o')+1]).parent
export=runpy.run_path('/workspace/works/tests/native/codex/exporter.py')['export_roots']
dest=Path('/reports/owned-cleanup');dest.mkdir(mode=0o700)
parent.send_signal(signal.SIGSTOP)
before=export({'controlled':out,'runner':trace},dest/'before-controller-cleanup');(dest/'before-export.json').write_text(json.dumps(before,indent=2)+'\n')
fd=os.pidfd_open(controller.pid);assert controller.create_time()==1796781763.65
signal.pidfd_send_signal(fd,signal.SIGINT);select.select([fd],[],[]);os.close(fd)
after=export({'controlled':out,'runner':trace},dest/'after-controller-cleanup');(dest/'after-export.json').write_text(json.dumps(after,indent=2)+'\n')
report=json.loads((out/'controller.json').read_text());obs=Path('/reports/task045-cycle-observation');raw=(obs/'before-cleanup-terminal.bin').read_bytes();row=json.loads((obs/'before-cleanup.json').read_text());assert row['raw_pty']['attribute']=='view.output' and row['raw_pty']['bytes']==len(raw) and row['raw_pty']['sha256']==hashlib.sha256(raw).hexdigest()
receipt={'diagnostic':'INCOMPLETE owner-authorized interrupt at concrete original empty-input guard, not acceptance outcome','parent_pid':10,'parent_birth':1796781762.34,'controller_pid':23,'controller_birth':1796781763.65,'model_main':report.get('main'),'model_aux':report.get('aux'),'phases':report.get('phases'),'forced_cleanup':report.get('forced_cleanup'),'raw_pty_bytes':len(raw),'raw_pty_sha256':hashlib.sha256(raw).hexdigest(),'raw_pty_literal_6n_queries':raw.count(b'\x1b[6n'),'raw_pty_provenance':'bytes(case.view.output) in original main finally BEFORE case.view.close; no additional PTY reader or renderedframe substitution','auth_profile_roots_exported':False,'exports_before_temporary_delete':True,'input_redraw_retry':False}
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
assert parent.create_time()==1796781762.34;parent.send_signal(signal.SIGCONT);print(json.dumps(receipt))
