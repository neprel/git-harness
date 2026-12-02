// Probe only: no socket, native send, registration or configuration installation.
import type { ExtensionAPI } from '@earendil-works/pi-coding-agent'
import { appendFileSync, readFileSync, realpathSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { createHash, randomUUID } from 'node:crypto'
export default function(pi:ExtensionAPI){
 const loadedPath=realpathSync(fileURLToPath(import.meta.url));const epoch=randomUUID()
 const birth=readFileSync('/proc/self/stat','utf8').split(') ').at(-1)!.split(' ')[19]
 const record=(kind:string,value:object={})=>appendFileSync('/evidence/plugin.jsonl',JSON.stringify({kind,pid:process.pid,birth,epoch,cwd:process.cwd(),loadedPath,sourceSha256:createHash('sha256').update(readFileSync(loadedPath)).digest('hex'),...value})+'\n')
 record('factory')
 pi.on('session_start',(event,ctx)=>record('start',{reason:event.reason,contextCwd:ctx.cwd,sessionID:ctx.sessionManager.getSessionId()}))
 pi.on('session_shutdown',event=>record('shutdown',{reason:event.reason}))
}
