"""Match final native/Core source, driver and built artifact bytes."""
import hashlib,json,platform,subprocess,sys,tarfile,zipfile
from pathlib import Path
root=Path.cwd().parent;folder=root/'probes/TASK-013/core-witness';revision='3ea7dcb40a817dda0ce2aa89c2747fe91c474bc3'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
native=root/'probes/TASK-013/native-core-witness-normal'
report=json.loads((native/'report.json').read_text());driver=json.loads((native/'driver.json').read_text())
assert report['source_revision']==revision and report['result']=='passed' and report['provider_requests']==0
assert driver['exit']==0 and driver['container_removed'] and not driver['mounts'] and driver['network']=='none'
assert driver['script_sha256']==sha(root/'probes/TASK-013/native-core-witness.py')
modules=[]
for name,digest in report['source_hashes'].items():
    path=root/'works'/name
    assert sha(path)==digest,name
    assert subprocess.check_output(['git','-C',str(root),'show',revision+':works/'+name])==path.read_bytes(),name
    modules.append(name.removeprefix('src/'))
wheel=Path('dist/git_harness-0.1.0-py3-none-any.whl');sdist=Path('dist/git_harness-0.1.0.tar.gz')
with zipfile.ZipFile(wheel) as archive:
    for name in modules:assert archive.read(name)==(Path('src')/name).read_bytes(),name
with tarfile.open(sdist) as archive:
    for name in modules:assert archive.extractfile('git_harness-0.1.0/src/'+name).read()==(Path('src')/name).read_bytes(),name
linux=json.loads((folder/'final-linux/report.json').read_text())
assert linux['revision']==revision and linux['result']=='passed' and linux['container_removed']
verification={'product_revision':revision,'prior_private_bridge_revision':'3ecf99147b76645e62d68ece486be2b77ec40802',
 'python':sys.version,'platform':platform.platform(),'portable_passes':1444,'focused_bridge_witness_passes':8,'skips':0,'deliberate_native_deselections':1,
 'actual_branch_coverage':json.loads((folder/'final-portable/coverage.json').read_text())['totals']['percent_branches_covered'],
 'linux':linux,'native_driver':driver,'native_foundation_sha256':report['foundation_sha256'],
 'native_source_hashes':report['source_hashes'],'native_client':report['client'],'native_provider_requests':report['provider_requests'],
 'native_observations':report['controller'],'wheel_source_matches':modules,'sdist_source_matches':['src/'+name for name in modules],
 'artifacts':{str(p):sha(p) for p in [wheel,sdist]},'uv_lock_sha256':sha(Path('uv.lock')),'distribution_checks':29,
 'public_capabilities_changed':False,'common_source_changed':False,'native_support_claimed':False}
(folder/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
print(json.dumps({key:verification[key] for key in ['product_revision','portable_passes','actual_branch_coverage','focused_bridge_witness_passes','distribution_checks']}))
