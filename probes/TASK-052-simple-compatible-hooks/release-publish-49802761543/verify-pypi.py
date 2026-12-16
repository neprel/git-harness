"""Retain actual public PyPI files and inspect publisher/statement/certificate metadata.
Does not validate signatures, chains or transparency proofs; does not install.
"""
from pathlib import Path
import urllib.request,json,hashlib,base64,subprocess
p=Path(__file__).resolve().parent;r=p.parents[2];base=p.parent
h=lambda b:hashlib.sha256(b).hexdigest()
def read(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'git-harness-reviewer/1'}),timeout=60) as response:return response.read()
def save(n,v):(p/n).write_text(json.dumps(v,indent=2)+'\n')
version=read('https://pypi.org/pypi/git-harness/1.0.4/json');(p/'pypi-version.json').write_bytes(version);meta=json.loads(version)
assert meta['info']['name']=='git-harness' and meta['info']['version']=='1.0.4'
proof=json.loads((base/'candidate-artifact-proof.json').read_text());expected={Path(k).name:v for k,v in proof['artifacts'].items()}
assert {f['filename'] for f in meta['urls']}==set(expected)
rows=[];dest=p/'pypi-files';dest.mkdir(exist_ok=True)
for item in meta['urls']:
 name=item['filename'];assert not item['yanked'] and item['digests']['sha256']==expected[name]['sha256'] and item['size']==expected[name]['bytes']
 raw=read(item['url']);(dest/name).write_bytes(raw)
 build=p/'artifacts'/('distributions-deec1e38df799989c770ddeb9c2dd48b64fd691f')/name
 manual=base/'release-build-49801436932/artifacts/distributions-deec1e38df799989c770ddeb9c2dd48b64fd691f'/name
 assert raw==build.read_bytes()==manual.read_bytes()==(r/'works/dist'/name).read_bytes() and h(raw)==expected[name]['sha256']
 url='https://pypi.org/integrity/git-harness/1.0.4/'+name+'/provenance';original=read(url);(p/(name+'.provenance.json')).write_bytes(original);prov=json.loads(original)
 assert prov['version']==1 and len(prov['attestation_bundles'])==1
 bundle=prov['attestation_bundles'][0];assert bundle['publisher']=={'environment':'pypi','kind':'GitHub','repository':'neprel/git-harness','workflow':'release.yml'}
 assert len(bundle['attestations'])==1;att=bundle['attestations'][0];assert att['version']==1
 statement=json.loads(base64.b64decode(att['envelope']['statement'],validate=True));assert statement=={'_type':'https://in-toto.io/Statement/v1','subject':[{'name':name,'digest':{'sha256':expected[name]['sha256']}}],'predicateType':'https://docs.pypi.org/attestations/publish/v1','predicate':None}
 material=att['verification_material'];der=base64.b64decode(material['certificate'],validate=True);certfile=p/(name+'.certificate.der');certfile.write_bytes(der)
 text=subprocess.check_output(['openssl','x509','-inform','DER','-in',str(certfile),'-text','-noout']).decode();(p/(name+'.certificate.txt')).write_text(text)
 workflow='https://github.com/neprel/git-harness/.github/workflows/release.yml@refs/tags/v1.0.4'
 assert workflow in text
 for value in ['https://token.actions.githubusercontent.com','deec1e38df799989c770ddeb9c2dd48b64fd691f','refs/tags/v1.0.4','https://github.com/neprel/git-harness/actions/runs/49802761543/attempts/1']:
  assert value.encode() in der,value
 assert material['transparency_entries'] and att['envelope']['signature']
 rows.append({'filename':name,'bytes':len(raw),'sha256':h(raw),'PyPI_tag_build_manual_and_accepted_bytes_equal':True,'publisher':bundle['publisher'],'statement':statement,'certificate_SAN_tag_commit_run_metadata_match':True,'certificate_SHA256':h(der),'transparency_entries_present':len(material['transparency_entries']),'signature_chain_transparency_proofs_independently_validated':False,'upload_time':item['upload_time_iso_8601']})
save('pypi-file-provenance-verification.json',{'verdict':'PUBLISHED FILES AND PROVENANCE METADATA PASS','run':49802761543,'tag':'v1.0.4','head':'deec1e38df799989c770ddeb9c2dd48b64fd691f','files':rows,'limitations':['No independent cryptographic signature/certificate-chain/Merkle/transparency proof verification','No installation or owner state change; manager performs isolated PyPI install separately']});print('Actual PyPI files and provenance metadata PASS:',len(rows))
