// Probe-only read-only Unix endpoint; no common owner, registration or send action.
import type { ExtensionAPI } from '@earendil-works/pi-coding-agent'
import { createServer } from 'node:net'
import { appendFileSync, chmodSync, mkdtempSync, lstatSync, unlinkSync, rmdirSync, writeFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { TextDecoder } from 'node:util'
export default function (pi:ExtensionAPI) {
 const agent_id=randomUUID();let close:undefined|(()=>void)
 const record=(kind:string,value:object={})=>appendFileSync('/evidence/plugin.jsonl',JSON.stringify({kind,pid:process.pid,agent_id,...value})+'\n')
 pi.on('session_start',(_event,ctx)=>{
  const session_id=ctx.sessionManager.getSessionId()
  const directory=mkdtempSync('/tmp/task014-socket-');chmodSync(directory,0o700)
  const path=directory+'/endpoint';const connections=new Set<any>()
  const server=createServer(socket=>{
   connections.add(socket);socket.setTimeout(700,()=>socket.destroy());socket.on('error',()=>{});socket.on('close',()=>connections.delete(socket))
   let data=Buffer.alloc(0);let used=false
   socket.on('data',chunk=>{
    if(used)return
    data=Buffer.concat([data,chunk]);if(data.length>4096){used=true;record('rejected-frame');socket.destroy();return}
    if(!data.includes(10))return
    used=true
    try{
     if(data.at(-1)!==10||data.subarray(0,-1).includes(10))throw Error('multiple frames')
     const raw=new TextDecoder('utf-8',{fatal:true}).decode(data.subarray(0,-1));const request=JSON.parse(raw)
     if(JSON.stringify(request)!==raw||JSON.stringify(Object.keys(request))!==JSON.stringify(['agent_id','session_id','challenge']))throw Error('noncanonical request')
     if(typeof request.challenge!=='string'||request.challenge.length!==32)throw Error('challenge')
     let status='unknown'
     if(request.agent_id===agent_id&&request.session_id===session_id){pi.getSessionName();status='observed';record('readonly-action')}
     socket.end(JSON.stringify({...request,status})+'\n')
    }catch{record('rejected-frame');socket.destroy()}
   })
  })
  server.on('error',error=>record('server-error',{code:(error as any).code}))
  server.listen(path,()=>{
   chmodSync(path,0o600);const identity=lstatSync(path)
   close=()=>{
    for(const socket of connections)socket.destroy()
    // Node server.close owns its socket unlink; never remove a replacement path.
    server.close(()=>{try{rmdirSync(directory)}catch{record('cleanup-directory-refused')}})
   }
   const descriptor={agent_id,session_id,path,pid:process.pid,inode:String(identity.ino)}
   writeFileSync('/evidence/socket.json',JSON.stringify(descriptor),{mode:0o600});record('start',{session_id})
  })
 })
 pi.on('session_shutdown',event=>{record('shutdown',{reason:event.reason});close?.()})
}
