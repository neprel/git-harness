"""Install only tmux/system dependencies from authenticated official distro repos."""
import hashlib,json,os,platform,re,subprocess,traceback
from pathlib import Path
from urllib.parse import urlsplit

out=Path('/evidence');out.mkdir()
EXPECTED={'libevent-core-2.1-7': {'version': '2.1.12-stable-8+deb12u1', 'sha256': '1d5abb9b85276cd3e1221901323d3c3bc29a88843a472f3c0aafff1181526e65'}, 'libutempter0': {'version': '1.2.1-3', 'sha256': '7e637ec93daa487f5729640da48a059f4c960dbf6d56d53a711e3200e0b8b4b7'}, 'tmux': {'version': '3.3a-3', 'sha256': 'bbf91233312841253fb0c79c28d28d08680d23056674b4499aac14bd4831ac28'}}
report={'native_invocations':0,'model_requests':0,'tmux_invocations':0,'commands':[]}

def run(argv,timeout=180):
 assert argv[0] in {'apt-get','apt-cache','dpkg-query','dpkg-deb'}
 result=subprocess.run(argv,capture_output=True,text=True,timeout=timeout,env={**os.environ,'DEBIAN_FRONTEND':'noninteractive'})
 report['commands'].append({'argv':argv,'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
 assert result.returncode==0,(argv,result.stderr)
 return result.stdout

def packages():
 rows=run(['dpkg-query','-W','-f=${Package}\t${Version}\t${Architecture}\n'])
 return {line.split('\t')[0]:line.split('\t')[1:] for line in rows.splitlines()}

def native_artifacts():
 manifest=json.loads(Path('/opt/native/manifest.json').read_text())
 values={name:hashlib.sha256(Path(row['executable']).read_bytes()).hexdigest() for name,row in manifest['clients'].items()}
 node=manifest['node'];values['node']=hashlib.sha256((Path(node['directory'])/'bin/node').read_bytes()).hexdigest()
 values['manifest']=hashlib.sha256(Path('/opt/native/manifest.json').read_bytes()).hexdigest()
 values['ps']=hashlib.sha256(Path('/usr/bin/ps').read_bytes()).hexdigest()
 return values

try:
 report['architecture']=platform.machine();assert platform.machine()=='aarch64'
 report['os_release']=Path('/etc/os-release').read_text()
 sources={str(p):p.read_text() for p in [Path('/etc/apt/sources.list'),*Path('/etc/apt/sources.list.d').glob('*')] if p.is_file()}
 report['apt_sources']=sources
 uris=[]
 for text in sources.values():
  text='\n'.join(line for line in text.splitlines() if not line.lstrip().startswith('#'))
  assert not re.search(r'trusted\s*[:=]\s*yes',text,re.I)
  for uri in re.findall(r'https?://[^\s]+',text):
   assert urlsplit(uri).hostname in {'deb.debian.org','security.debian.org'}
   uris.append(uri)
 assert uris;report['official_repository_uris']=uris
 before=packages();report['native_before']=native_artifacts()
 auth=['-o','Acquire::AllowInsecureRepositories=false','-o','APT::Get::AllowUnauthenticated=false']
 run(['apt-get',*auth,'update'])
 report['signed_release_indexes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('/var/lib/apt/lists').glob('*InRelease')}
 assert report['signed_release_indexes']
 candidate=run(['apt-cache','policy','tmux'])
 version=re.search(r'Candidate: (\S+)',candidate).group(1);assert version==EXPECTED['tmux']['version']
 report['tmux_candidate']=version
 cache=Path('/tmp/task011-tmux-debs');cache.mkdir();(cache/'partial').mkdir()
 run(['apt-get',*auth,'-o','Dir::Cache::archives='+str(cache),'--yes','--no-install-recommends','install',*[name+'='+row['version'] for name,row in EXPECTED.items()]])
 after=packages();report['package_changes']={name:{'before':before.get(name),'after':row} for name,row in after.items() if before.get(name)!=row}
 assert 'tmux' in report['package_changes']
 artifacts=[];retained=Path('/opt/task011-tmux/debs');retained.mkdir(parents=True)
 for deb in cache.glob('*.deb'):
  fields=run(['dpkg-deb','--field',str(deb),'Package','Version','Architecture']).splitlines()
  meta=dict(line.split(': ',1) for line in fields);name=meta['Package'];ver=meta['Version']
  assert name in report['package_changes'] and after[name][0]==ver
  info=run(['apt-cache','show',name+'='+ver])
  digest=hashlib.sha256(deb.read_bytes()).hexdigest()
  assert 'SHA256: '+digest in info
  assert {'version':ver,'sha256':digest}==EXPECTED[name]
  uris=run(['apt-get',*auth,'--print-uris','download',name+'='+ver])
  assert digest in uris or 'SHA256' in info
  for uri in re.findall(r"'(https?://[^']+)'",uris):assert urlsplit(uri).hostname in {'deb.debian.org','security.debian.org'}
  (retained/deb.name).write_bytes(deb.read_bytes())
  artifacts.append({'filename':deb.name,'package':name,'version':ver,'architecture':meta['Architecture'],'size':deb.stat().st_size,'sha256':digest,'official_metadata':info,'download_uri_output':uris})
 assert {a['package'] for a in artifacts}==set(report['package_changes'])==set(EXPECTED)
 report['deb_artifacts']=artifacts
 report['native_after']=native_artifacts();assert report['native_before']==report['native_after']
 tmux=Path('/usr/bin/tmux');assert tmux.is_file() and os.access(tmux,os.X_OK)
 report['tmux_executable_sha256']=hashlib.sha256(tmux.read_bytes()).hexdigest()
 report['result']='provisioned_without_native_or_tmux_execution'
except Exception as error:
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:(out/'provision.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'result':report['result'],'package_changes':report.get('package_changes'),'native_invocations':0,'tmux_invocations':0},indent=2))
raise SystemExit(0 if report['result'].startswith('provisioned') else 1)
