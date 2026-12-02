import hashlib,json,subprocess
from pathlib import Path
repo=Path('/Users/neprel/W/Dev/N/git-harness')
image='sha256:f2667421cacb4eddb3115bcda3b7253be7edb9931d20e688540735e0364eaafd'
paths=subprocess.check_output(['git','ls-tree','-r','--name-only','134afb2f','works'],cwd=repo,text=True).splitlines()
expected={p[6:]:hashlib.sha256(subprocess.check_output(['git','show','134afb2f:'+p],cwd=repo)).hexdigest() for p in paths}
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
entry=Path(m['clients']['pi']['executable']);js=entry.parent/'modes/interactive/interactive-mode.js'
text=js.read_text();start=text.index('async handleReloadCommand()');block=text[start:text.index('async ',start+6)]
assert block.index('await this.session.reload(') < block.index('dismissReloadBox(this.editor)')
assert 'Reloaded keybindings, extensions, skills, prompts, themes, and context files' in block
print(json.dumps({'pi_reload_source_sha256':digest(js),'pi_reload_await_before_dismiss':True,'pi_completion_marker_present':True}))
print(json.dumps({'source_revision':'134afb2f','source_files_exact':len(expected),'installed_runtime_files_exact':len(files),'wheel_sha256':digest(wheel),'manifest':m,'uv':subprocess.check_output(['/usr/local/bin/uv','--version'],text=True).strip(),'native_invocations':0}))
'''.replace('EXPECTED',repr(expected))
before=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--workdir','/workspace/works','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=60)
 assert result.returncode==0,result.stderr
 lines=result.stdout.splitlines();value=json.loads(lines[-1]);value['pi_reload_source']=json.loads(lines[0]);value['image']=image
 Path('/tmp/task018-review-four-image.json').write_text(json.dumps(value,indent=2)+'\n')
 print('image source/wheel/111installed runtime/fivepins/Node/addon verified; Native0')
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 assert set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())==before
