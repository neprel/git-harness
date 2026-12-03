// Actual creation, scope, listen and close source; ordinary Node FS/Unix socket.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import * as fs from 'node:fs';
import {createServer} from 'node:net';
import {dirname,join,resolve} from 'node:path';
import {stripTypeScriptTypes} from 'node:module';
const source=stripTypeScriptTypes(fs.readFileSync(resolve(import.meta.dirname,'../../works/src/git_harness/harnesses/pi/extension.ts'),'utf8'));
const creation=source.split('\n').find(s=>s.includes('const directory ='));
assert.ok(creation);
const make=new Function('mkdtempSync','realpathSync','chmodSync',creation+';return directory');
const canonicalSource=source.split('\n').find(s=>s.startsWith('const canonicalFile = '));
const canonicalFile=new Function('join','realpathSync','dirname','resolve',canonicalSource+';return canonicalFile')(join,fs.realpathSync,dirname,resolve);
const begin=source.indexOf('    const scope'),end=source.indexOf('    current = scope',begin);
assert.ok(begin>=0&&end>begin);
const makeScope=new Function('directory','ctx','file','canonicalFile','realpathSync','createServer',source.slice(begin,end)+';return scope');
const closeStart=source.indexOf('  const close = async'),closeEnd=source.indexOf('  const respond =',closeStart);
const listenStart=source.indexOf('  const listen ='),listenEnd=source.indexOf('  pi.on("session_start"',listenStart);
assert.ok(closeStart>=0&&closeEnd>closeStart&&listenStart>closeEnd&&listenEnd>listenStart);
function operations(warnings){
 const warn=value=>warnings.push(value);
 const close=new Function('lstatSync','rmdirSync','warn',source.slice(closeStart,closeEnd)+';return close')(fs.lstatSync,fs.rmdirSync,warn);
 const listen=new Function('chmodSync','lstatSync','FRAME_MS','MAX_FRAME','same','respond',source.slice(listenStart,listenEnd)+';return listen')(fs.chmodSync,fs.lstatSync,2000,65536,()=>false,()=>assert.fail('unexpected message'));
 return {close,listen};
}
for(const alias of [false,true])await test('created '+(alias?'symlink':'canonical')+' root advertises canonical owned socket and cleans it',async()=>{
 const root=fs.realpathSync(fs.mkdtempSync('/tmp/gh-pi-directory-test-'));
 const real=join(root,'real'),link=join(root,'alias');fs.mkdirSync(real,{mode:0o700});fs.symlinkSync(real,link);
 const chosen=alias?link:real,warnings=[],calls=[];let original,directory,scope;
 try{
  directory=make(prefix=>{assert.equal(prefix,'/tmp/gh-pi-');calls.push('create');return original=fs.mkdtempSync(join(chosen,'gh-pi-'));},value=>{calls.push('realpath');return fs.realpathSync(value);},(value,mode)=>{calls.push('chmod');assert.equal(value,fs.realpathSync(value));assert.equal(mode,0o700);fs.chmodSync(value,mode);});
  assert.deepEqual(calls,['create','realpath','chmod']);assert.equal(directory,fs.realpathSync(directory));
  assert.equal(fs.statSync(original).ino,fs.statSync(directory).ino);assert.equal(fs.statSync(directory).mode&0o777,0o700);
  assert.equal(original===directory,!alias);
  const ctx={cwd:root,sessionManager:{getSessionId:()=> 'synthetic-session'}};
  scope=makeScope(directory,ctx,join(directory,'session.jsonl'),canonicalFile,fs.realpathSync,createServer);
  assert.equal(scope.directory,directory);assert.equal(scope.endpoint,join(directory,'native.sock'));
  const op=operations(warnings);await op.listen(scope);
  const socket=fs.lstatSync(scope.endpoint,{bigint:true});assert.ok(socket.isSocket());assert.equal(socket.ino,scope.inode);assert.equal(Number(socket.mode)&0o777,0o600);
  assert.equal(scope.endpoint,fs.realpathSync(scope.endpoint));
  await op.close(scope);assert.equal(scope.active,false);assert.equal(fs.existsSync(directory),false);assert.deepEqual(warnings,[]);
 }finally{if(scope?.server.listening)await new Promise(done=>scope.server.close(done));fs.rmSync(root,{recursive:true,force:true});}
});
await test('literal default /tmp creation canonicalizes same directory',()=>{
 let original,directory;
 try{directory=make(prefix=>original=fs.mkdtempSync(prefix),fs.realpathSync,fs.chmodSync);assert.equal(directory,fs.realpathSync(original));assert.equal(fs.statSync(original).ino,fs.statSync(directory).ino);}
 finally{if(directory||original)fs.rmdirSync(directory||original);}
});
await test('missing created directory refuses before chmod or advertisement',()=>{
 const root=fs.realpathSync(fs.mkdtempSync('/tmp/gh-pi-directory-missing-'));let chmod=false;
 try{assert.throws(()=>make(()=>join(root,'missing'),fs.realpathSync,()=>{chmod=true;}),error=>error.code==='ENOENT');assert.equal(chmod,false);}
 finally{fs.rmdirSync(root);}
});
await test('creation failure preserves original error and performs no fallback',()=>{
 const failure=Error('synthetic creation failure');let read=0,chmod=0;
 assert.throws(()=>make(()=>{throw failure},()=>{read++;},()=>{chmod++;}),error=>error===failure);assert.equal(read,0);assert.equal(chmod,0);
});
await test('realpath failure preserves error and performs no fallback',()=>{
 const failure=Error('synthetic resolution failure');let chmod=0;
 assert.throws(()=>make(()=>'/synthetic-created',()=>{throw failure},()=>{chmod++;}),error=>error===failure);assert.equal(chmod,0);
});
await test('existing close refuses another socket inode before removal',async()=>{
 const root=fs.realpathSync(fs.mkdtempSync('/tmp/gh-pi-directory-inode-')),endpoint=join(root,'native.sock'),server=createServer(),warnings=[];
 try{
  await new Promise((accept,reject)=>{server.once('error',reject);server.listen(endpoint,accept)});
  const scope={active:true,connections:new Set(),endpoint,server,directory:root,inode:fs.lstatSync(endpoint,{bigint:true}).ino+1n};
  await operations(warnings).close(scope);assert.equal(server.listening,true);assert.equal(fs.existsSync(endpoint),true);assert.deepEqual(warnings,['endpoint changed; automatic cleanup is unknown']);
 }finally{if(server.listening)await new Promise(done=>server.close(done));fs.rmdirSync(root);}
});
