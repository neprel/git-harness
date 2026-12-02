"""One finite three-node remaining-failure diagnostic, not a required-gate pass or automatic retry."""
import json
import subprocess
import tempfile
from pathlib import Path

product = Path.cwd()
assert product.name == 'works'
probe = product.parent / 'probes/TASK-018/hosted-910f'
image = json.loads((probe / 'failed-cases-image.json').read_text())['image']
selected = json.loads((probe / 'failed-cases-nodes.json').read_text())
assert tuple(selected) == ('claude', 'antigravity', 'codex')
assert sum(map(len, selected.values())) == 3
assert selected == {
 'claude': ['tests/native/test_claude.py::test_channels_existing_tui'],
 'antigravity': ['tests/native/test_antigravity.py::test_existing_tui_native_delivery_and_triggers'],
 'codex': ['tests/native/test_cross_harness_cycle.py::test_one_core_cycle_loads_context_and_appends_at_each_switch']}
bounds = {'claude': 360, 'antigravity': 90, 'codex': 480}
# Normal pytest/capsule assertions stay strict. Export only existing count/hash
# summaries and bounded failure facts after pytest exits, including failure exits.
program = '''import json,subprocess,sys
from pathlib import Path
from scripts.report_ci import summarize
client=sys.argv[1];nodes=json.loads(sys.argv[2])
code=subprocess.call([sys.executable,'-m','pytest','-o','addopts=','-m','native',
 '--strict-markers','-q','--junitxml','/tmp/native-junit.xml','--basetemp','/tmp/native-tests',
 '--native-manifest','/opt/task018/native/manifest.json','--native-client',client,*nodes])
report=summarize(Path('/tmp/native-junit.xml'))
paths=list(Path('/tmp/native-tests').glob('*/native-failure.json'))
assert len(paths)<=5 and all(p.stat().st_size<=2048 for p in paths)
report.update(scope='targeted failed-node diagnostic only',client=client,exit=code,
 selected_nodes=nodes,failure_facts=[json.loads(p.read_text()) for p in paths])
if code and not paths:
 from tests.support.native_isolation import junit_failure_locations
 report['failure_facts']=junit_failure_locations(Path('/tmp/native-junit.xml'))
observations=sorted({p.resolve() for p in Path('/tmp/native-tests').glob('*/native-observation.json')})
assert len(observations)<=2 and all(p.stat().st_size<=2048 for p in observations)
report['observations']=[json.loads(p.read_text()) for p in observations]
Path('/tmp/failed-diagnostic.json').write_text(json.dumps(report,indent=2)+'\\n')
if code and client=='claude':
 pattern='*/channels-evidence/last-frame.txt'
 screens=list(Path('/tmp/native-tests').glob(pattern));assert 1<=len(screens)<=2
 screen=screens[0];assert screen.stat().st_size<=1048576
 text=screen.read_text()
 assert len(text.encode())<=8192
 Path('/tmp/private-controlled-screen.txt').write_text(text)
sys.exit(code)
'''
private_root = Path(tempfile.mkdtemp(prefix='task018-failed-cases-private-'))
Path('/tmp/task018-failed-cases-private-location').write_text(str(private_root))
results = []
for client, nodes in selected.items():
    container = None
    record = {'client': client, 'selected_nodes': nodes, 'scope': 'targeted diagnostic only'}
    try:
        container = subprocess.check_output([
            'docker','create','--network','none','--dns','127.0.0.1','--init','--cpus','2',
            '--memory','2g','--pids-limit','256','--cap-drop','ALL','--cap-add','SYS_PTRACE',
            '--cap-add','NET_BIND_SERVICE','--add-host','api.anthropic.com:127.0.0.1',
            '--add-host','platform.claude.com:127.0.0.1','--security-opt','no-new-privileges',
            '--workdir','/workspace/works','--entrypoint','/usr/local/bin/uv',image,
            'run','--locked','--offline','--no-sync','python','-c',program,client,json.dumps(nodes)
        ],text=True).strip()
        with tempfile.TemporaryFile() as output:
            started = subprocess.run(['docker','start','--attach',container],stdout=output,
                                     stderr=subprocess.STDOUT,timeout=bounds[client])
        record['docker_start_exit'] = started.returncode
        inspection=json.loads(subprocess.check_output(['docker','inspect',container],text=True))[0]
        assert inspection['Mounts']==[] and inspection['HostConfig']['NetworkMode']=='none'
        record.update(inner_exit=inspection['State']['ExitCode'],mounts=[],network='none',image=image)
        if record['inner_exit'] != 0 and client == 'claude':
            private_screen = private_root / (client+'-screen.txt')
            copied = subprocess.run(['docker','cp',container+':/tmp/private-controlled-screen.txt',str(private_screen)],capture_output=True)
            record['private_screen_export_exit'] = copied.returncode
            assert copied.returncode == 0 and private_screen.stat().st_size <= 8192
            private_screen.chmod(0o600)
            record['private_screen_bytes'] = private_screen.stat().st_size
    except Exception as error:
        record['driver_error_type'] = type(error).__name__
    finally:
        if container:
            try:
                with tempfile.TemporaryDirectory(prefix='task018-safe-report-') as temporary:
                    target=Path(temporary)/'report.json'
                    exported=subprocess.run(['docker','cp',container+':/tmp/failed-diagnostic.json',
                                             str(target)],capture_output=True)
                    record['report_export_exit']=exported.returncode
                    if exported.returncode==0:
                        report=json.loads(target.read_text())
                        record['report']=report
                        (probe/('failed-cases-'+client+'.json')).write_text(json.dumps(report,indent=2)+'\n')
            except Exception as error:
                record['report_export_error_type']=type(error).__name__
            finally:
                try:
                    removed=subprocess.run(['docker','rm','--force',container],capture_output=True)
                    record['container_remove_exit']=removed.returncode
                except Exception as error:
                    record['container_remove_error_type']=type(error).__name__
                finally:
                    try:
                        absent=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
                        record['container_absence_verified']=(
                            absent.returncode==1 and 'no such object' in absent.stderr.lower())
                    except Exception as error:
                        record['container_absence_verified']=False
                        record['container_inspection_error_type']=type(error).__name__
        record['diagnostic_failed']=(
            'driver_error_type' in record or 'report_export_error_type' in record
            or record.get('report_export_exit')!=0 or record.get('inner_exit')!=0
            or record.get('container_remove_exit')!=0
            or not record.get('container_absence_verified',False))
        results.append(record)
        (probe/'failed-cases-results.json').write_text(json.dumps(results,indent=2)+'\n')
# Raw console is never exported; only bounded safe JSON belongs in the probe record.
print(json.dumps(results,indent=2))

raise SystemExit(int(any(row["diagnostic_failed"] for row in results)))
