// Probe only; no public adapter, ownership publication or accepted receipt.
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent"
import { appendFileSync, existsSync, readFileSync } from "node:fs"
import { randomUUID } from "node:crypto"
export default function (pi: ExtensionAPI) {
 const epoch=randomUUID(); let issued=false; let timer: ReturnType<typeof setInterval>|undefined
 const record=(kind:string,value:object={})=>appendFileSync('/evidence/plugin.jsonl',JSON.stringify({kind,epoch,pid:process.pid,...value})+'\n')
 const text='/gh-should-not-execute TASK014_QUEUED_FOLLOWUP'
 pi.registerCommand('gh-should-not-execute',{description:'negative literal expansion control',handler:async()=>{record('unexpected-command')}})
 pi.on('input',async(event,ctx)=>{
  if(event.text!==text)return {action:'continue'}
  record('input-held',{source:event.source,pending:ctx.hasPendingMessages()})
  const deadline=Date.now()+20000
  while(!existsSync('/tmp/task014-input-release')&&Date.now()<deadline)await new Promise(r=>setTimeout(r,20))
  if(!existsSync('/tmp/task014-input-release'))throw new Error('input gate timeout')
  record('input-released',{pending:ctx.hasPendingMessages()});return {action:'continue'}
 })
 pi.on('session_start',(_event,ctx)=>{
  record('start',{sessionID:ctx.sessionManager.getSessionId()})
  timer=setInterval(()=>{
   if(existsSync('/evidence/provider-held')&&!issued){
    issued=true;const result=pi.sendUserMessage(text,{deliverAs:'followUp'})
    record('send-return',{returnUndefined:result===undefined,pending:ctx.hasPendingMessages(),idle:ctx.isIdle(),status:'uncertain'})
   }
   if(issued&&ctx.hasPendingMessages())record('pending-observed')
  },30)
 })
 pi.on('agent_end',(_event,ctx)=>record('agent-end',{pending:ctx.hasPendingMessages(),sessionID:ctx.sessionManager.getSessionId()}))
 pi.on('session_shutdown',(event)=>{if(timer)clearInterval(timer);record('shutdown',{reason:event.reason})})
}
