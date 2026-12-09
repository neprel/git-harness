import json,os,signal,select,runpy,psutil
from pathlib import Path
parent=psutil.Process(10);controller=psutil.Process(23)
assert parent.create_time()==1796779255.19 and controller.create_time()==1796779256.64
assert parent.cmdline()[1:3]==['scripts/run_native.py','--inside']
assert '/workspace/works/tests/native/cycle_controller.py' in controller.cmdline()
assert 10 in [p.pid for p in controller.parents()]
args=controller.cmdline();i=args.index('/workspace/works/tests/native/cycle_controller.py');root,out,manifest=map(Path,args[i+1:i+4])
assert root==Path('/tmp/gh-cycle-8b56w8dp/native') and out==Path('/tmp/gh-cycle-8b56w8dp/controlled')
trace=Path('/tmp/native-tests-b6rayosx/test_one_core_cycle_loads_cont0/cycle-evidence')
dest=Path('/reports/owned-cleanup');dest.mkdir(mode=0o700)
export=runpy.run_path('/workspace/works/tests/native/codex/exporter.py')['export_roots']
parent.send_signal(signal.SIGSTOP)
assert parent.create_time()==1796779255.19
before=export({'native':root,'controlled':out,'runner':trace},dest/'before-controller-cleanup')
(dest/'before-export.json').write_text(json.dumps(before,indent=2)+'\n')
fd=os.pidfd_open(controller.pid)
assert controller.create_time()==1796779256.64
signal.pidfd_send_signal(fd,signal.SIGINT)
select.select([fd],[],[])
os.close(fd)
after=export({'controlled':out,'runner':trace},dest/'after-controller-cleanup')
(dest/'after-export.json').write_text(json.dumps(after,indent=2)+'\n')
assert (out/'controller.json').is_file()
report=json.loads((out/'controller.json').read_text())
receipt={'diagnostic':'INCOMPLETE; owner-authorized signal at proven original empty-input wait; not native acceptance failure','parent_pid':10,'parent_birth':1796779255.19,'controller_pid':23,'controller_birth':1796779256.64,'controller_signal':'SIGINT after precleanup export','model_main':report.get('main'),'model_aux':report.get('aux'),'phases':report.get('phases'),'forced_cleanup':report.get('forced_cleanup'),'exports_before_temporary_delete':True,'input_redraw_retry':False}
(dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
assert parent.create_time()==1796779255.19
parent.send_signal(signal.SIGCONT)
print(json.dumps(receipt))
