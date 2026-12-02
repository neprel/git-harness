// Actual invoke/validator/startup-warning source; controlled EventEmitter helper.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {EventEmitter} from 'node:events';
import {readFileSync} from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
import {resolve} from 'node:path';
const file=resolve(import.meta.dirname,'../../works/src/git_harness/harnesses/pi/extension.ts');
const source=stripTypeScriptTypes(readFileSync(file,'utf8'));
const begin=source.indexOf('function helperDiagnostic('),end=source.indexOf('export default function',begin);
assert.ok(begin>=0&&end>begin);
const codes=new Set(JSON.parse(source.match(/const failureCodes = new Set\((\[[^\]]+\])\)/)[1]));
const factory=new Function('spawn','helper','HELPER_MS','MAX_FRAME','failureCodes','process','setTimeout','clearTimeout',source.slice(begin,end)+'\nreturn {invoke,helperDiagnostic};');
const wb=source.indexOf('const code = error instanceof Error && failureCodes.has(error.message)'),we=source.indexOf('await close(scope)',wb);
assert.ok(wb>=0&&we>wb);
const warning=new Function('error','helperDiagnostic','failureCodes','warn',source.slice(wb,we));
const base='git-harness Pi helper unverified: native_operation\n';
function fixture(stderr,{code=1,stdout='',hold=false}={}){
 const calls=[],timers=[];
 const spawn=(command,args,options)=>{
  calls.push(['spawn',command,args,options.cwd]);const child=new EventEmitter();
  child.stdout=new EventEmitter();child.stderr=new EventEmitter();child.stdin=new EventEmitter();
  child.kill=(...args)=>calls.push(['kill',...args]);
  child.stdin.end=data=>{calls.push(['input',data]);if(!hold)queueMicrotask(()=>{
   child.stdout.emit('data',Buffer.from(stdout));child.stderr.emit('data',Buffer.from(stderr));child.emit('close',code);
  });};return child;
 };
 const api=factory(spawn,['never-executed','-m','fake'],5000,65536,codes,{env:{}},
  (callback,ms)=>{const timer={callback,ms,cleared:false};timers.push(timer);return timer;},timer=>{timer.cleared=true;});
 return {...api,calls,timers,warning(error){const output=[];warning(error,api.helperDiagnostic,codes,value=>output.push(value));return output;}};
}
await test('valid six fixed codes preserve base refusal, once, timer and prefix',async()=>{
 const f=fixture(base+'git-harness Pi helper diagnostic: 1,5,2,73,1,218\n');let error;
 try{await f.invoke('prepare',{private:'PRIVATE_PAYLOAD'},'/private/fake');}catch(value){error=value;}
 assert.ok(error instanceof Error);assert.equal(error.message,'native_operation');assert.deepEqual(error.diagnostic,[1,5,2,73,1,218]);
 assert.deepEqual(f.warning(error),['startup did not verify Core registration [native_operation] [d:1,5,2,73,1,218]']);
 assert.equal(f.calls.filter(c=>c[0]==='spawn').length,1);assert.equal(f.calls.filter(c=>c[0]==='input').length,1);
 assert.deepEqual(f.timers.map(t=>[t.ms,t.cleared]),[[5000,true]]);assert.ok(!f.warning(error).join('').includes('PRIVATE_PAYLOAD'));
});
for(const stderr of [base,base.replaceAll('\n','\r\n'),base+'\n','git-harness Pi helper unverified: PRIVATE_PAYLOAD\n','PRIVATE_PAYLOAD /private/path\n',base+'unexpected PRIVATE_PAYLOAD\n']){
 await test('legacy code/fallback unchanged '+JSON.stringify(stderr.slice(0,40)),async()=>{
  const match=/^git-harness Pi helper unverified: ([a-z_]+)\r?\n$/.exec(stderr),expected=match&&codes.has(match[1])?match[1]:'helper_failed';
  const f=fixture(stderr);await assert.rejects(f.invoke('register',{},'/private/fake'),e=>e.message===expected&&e.diagnostic===undefined);
 });
}
for(const suffix of ['1,14,2,1,1,1','1,1,12,1,1,1','1,1,2,1,12,1','4,1,2,1,1,1','1,1,2,-1,1,1','1,1,2,1000000,1,1','1,1,2,1,1','1,1,2,1,1,1,1','PRIVATE_PAYLOAD']){
 await test('malformed/range fallback '+suffix,async()=>{const f=fixture(base+'git-harness Pi helper diagnostic: '+suffix+'\n');await assert.rejects(f.invoke('prepare',{},'/private/fake'),e=>e.message==='helper_failed'&&e.diagnostic===undefined);});
}
for(const value of [undefined,null,{},[1,2],[1,2,3,4,5,'PRIVATE_PAYLOAD'],[1,2,3,4,5,NaN],[1,2,3,4,5,Infinity],[1,2,3,4,-1,0]]){
 await test('malformed warning data not echoed '+String(value),()=>{const f=fixture(base);assert.deepEqual(f.warning(Object.assign(Error('native_operation'),{diagnostic:value})),['startup did not verify Core registration [native_operation]']);});
}
await test('unknown zero codes do not invent source identity',async()=>{const f=fixture(base+'git-harness Pi helper diagnostic: 0,0,0,0,0,0\n');await assert.rejects(f.invoke('prepare',{},'/private/fake'),e=>e.message==='native_operation'&&e.diagnostic.every(v=>v===0));});
await test('successful stdout protocol/ordinary stderr unchanged',async()=>{const reply={target:'/private/fake.json',launch_directory:'/private/fake'},f=fixture('PRIVATE_PAYLOAD',{code:0,stdout:JSON.stringify(reply)});assert.deepEqual(await f.invoke('prepare',{value:1},'/private/fake'),reply);assert.equal(f.calls.filter(c=>c[0]==='spawn').length,1);});
await test('existing helper5000 expiry kill/refusal has no retry',async()=>{const f=fixture('',{hold:true}),pending=f.invoke('prepare',{},'/private/fake');assert.equal(f.timers[0].ms,5000);f.timers[0].callback();await assert.rejects(pending,/installed Core helper deadline expired/);assert.equal(f.calls.filter(c=>c[0]==='spawn').length,1);assert.deepEqual(f.calls.filter(c=>c[0]==='kill'),[['kill','SIGKILL']]);});
