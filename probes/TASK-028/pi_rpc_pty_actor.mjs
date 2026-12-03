// Ordinary Node host for actual extension callbacks; no Pi SDK/client imports.
import * as fs from 'node:fs';
import {createServer} from 'node:net';
import {dirname,join,resolve} from 'node:path';
import {createInterface} from 'node:readline';
import {stripTypeScriptTypes} from 'node:module';
const source=stripTypeScriptTypes(fs.readFileSync(resolve(import.meta.dirname,'../../works/src/git_harness/harnesses/pi/extension.ts'),'utf8'));
const root=fs.realpathSync(process.argv[2]);
const directory=join(root,'socket');fs.mkdirSync(directory,{mode:0o700});
const profile=join(root,'profile'),sessions=join(profile,'sessions');fs.mkdirSync(sessions,{recursive:true});
const file=join(sessions,'synthetic.jsonl');fs.writeFileSync(file,'');
const sid='11111111-1111-4111-8111-111111111111';
const ctx={cwd:root,mode:'tui',isIdle:()=>true,hasPendingMessages:()=>false,sessionManager:{getSessionId:()=>sid,getSessionFile:()=>file,getLeafId:()=>null,getSessionDir:()=>sessions}};
const scope={ctx,sid,file,launch:root,directory,endpoint:join(directory,'native.sock'),server:createServer(),active:true,closing:false,connections:new Set()};
function part(start,end){const a=source.indexOf(start),b=source.indexOf(end,a);if(a<0||b<=a)throw Error('source boundary');return source.slice(a,b);}
const same=source.split('\n').find(s=>s.startsWith('const same ='));
const canonical=source.split('\n').find(s=>s.startsWith('const canonicalFile ='));
const functions=[same,canonical,part('  const snapshot =','  const close ='),part('  const close =','  const respond ='),part('  const respond =','  const listen ='),part('  const listen =','  pi.on("session_start"')].join('\n');
const api=new Function('scope','realpathSync','dirname','join','resolve','getAgentDir','VERSION','clientEntry','explicitExtension','pi','lstatSync','rmdirSync','chmodSync','warn','FRAME_MS','MAX_FRAME',
 'let current=scope;\n'+functions+'\nreturn {snapshot,listen,close};')(
 scope,fs.realpathSync,dirname,join,resolve,()=>profile,'0.80.6',file,false,
 {getSessionName:()=> 'synthetic',sendUserMessage:()=>{throw Error('unexpected mutator')}},
 fs.lstatSync,fs.rmdirSync,fs.chmodSync,()=>{},2000,65536);
createInterface({input:process.stdin}).on('line',async line=>{
 const command=JSON.parse(line);
 if(command.operation==='setup'){
  scope.owner=command.owner;scope.receipt={context:api.snapshot(scope)};
  await api.listen(scope);fs.writeFileSync(join(root,'ready'),JSON.stringify({node:process.versions.node,stdoutTTY:process.stdout.isTTY===true}));
 }else if(command.operation==='flood'){
  fs.writeFileSync(join(root,'output-start'),'started');
  const data=Buffer.alloc(65536,120);
  for(let i=0;i<(command.chunks??256);i++)process.stdout.write(data);
  fs.writeFileSync(join(root,'output-done'),'completed');
 }else if(command.operation==='quit'){
  await api.close(scope);process.exit(0);
 }else throw Error('unknown controlled operation');
});
