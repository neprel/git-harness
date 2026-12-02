import hashlib,json,subprocess
from pathlib import Path
repo=Path('/Users/neprel/W/Dev/N/git-harness')
image=json.loads((repo/'probes/TASK-018/hosted-910f/failed-cases-image.json').read_text())['image']
paths=subprocess.check_output(['git','ls-tree','-r','--name-only','becb34ff','works'],cwd=repo,text=True).splitlines()
expected={p[6:]:hashlib.sha256(subprocess.check_output(['git','show','becb34ff:'+p],cwd=repo)).hexdigest() for p in paths}
program='''import hashlib,json,subprocess,platform
from pathlib import Path
root=Path('/workspace/works')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
expected=EXPECTED
for path,sha in expected.items():assert digest(root/path)==sha,path
installed=next((root/'.venv/lib').glob('python*/site-packages/git_harness'))
files=[p for p in installed.rglob('*') if p.suffix in {'.py','.ts','.js'}]
assert len(files)==111
assert all(p.read_bytes()==(root/'src/git_harness'/p.relative_to(installed)).read_bytes() for p in files)
wheel=Path('/tmp/git_harness-1.0.0-py3-none-any.whl')
assert digest(wheel)=='237d698b9620bb40e7c28e793aaaf4d4a2a8ac018336a8df1c20c514c60f6083'
m=json.loads(Path('/opt/task018/native/manifest.json').read_text())
assert m['schema_version']==1 and set(m['clients'])=={'codex','claude','opencode','pi','antigravity'}
versions={'codex':'0.165.0','claude':'2.1.295','opencode':'2.0.23','pi':'0.80.6','antigravity':'1.5.20'}
for name,version in versions.items():
 p=m['clients'][name];assert p['version']==version and digest(Path(p['executable']))==p['sha256']
 if name!='antigravity':assert digest(root/('tests/native/locks/'+name+'.json'))==p['lock_sha256']
 else:
  pin=root/'tests/native/antigravity/pin.json';assert digest(pin)==p['pin_sha256']
  assert all(p[k]==v for k,v in json.loads(pin.read_text()).items())
addon=m['clients']['pi']['optional_arm_addon'];assert digest(Path(addon['path']))==addon['sha256']=='38ce36bb76a741d23d3bcedafd4f84965ed9b7e12aef30f80cfb2b07035df0cf'
node=Path(m['node']['directory'])/'bin/node'
assert m['node']['version']=='22.19.0' and digest(node)==m['node']['sha256']=='79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f'
assert platform.machine()=='aarch64'
result=subprocess.run(['/workspace/works/.venv/bin/python','-m','pytest','-o','addopts=','-m','native','--collect-only','-q','--native-manifest','/opt/task018/native/manifest.json','--native-client','claude','tests/native/test_claude.py::test_channels_existing_tui','tests/native/test_antigravity.py::test_existing_tui_native_delivery_and_triggers','tests/native/test_cross_harness_cycle.py::test_one_core_cycle_loads_context_and_appends_at_each_switch'],capture_output=True,text=True,timeout=20)
assert result.returncode==0 and '3 tests collected' in result.stdout
print(json.dumps({'source_revision':'becb34ff','failed_nodes_collected':3,'source_files_exact':len(expected),'installed_runtime_files_exact':len(files),'wheel_sha256':digest(wheel),'manifest':m,'uv':subprocess.check_output(['/usr/local/bin/uv','--version'],text=True).strip(),'native_invocations':0}))
'''.replace('EXPECTED',repr(expected))
before=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--workdir','/workspace/works','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=60)
 assert result.returncode==0,result.stderr
 value=json.loads(result.stdout);value['image']=image
 (repo/'probes/TASK-018/hosted-910f/failed-cases-image-check.json').write_text(json.dumps(value,indent=2)+'\n')
 print('image source/wheel/111installed runtime/fivepins/Node/addon verified; Native0')
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 absent=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
 assert absent.returncode==1 and 'no such object' in absent.stderr.lower()
