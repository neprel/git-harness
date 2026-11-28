// Probe only: documented native lifecycle and stale-instance actions; no owner publication.
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent"
import { appendFileSync, existsSync, readFileSync, writeFileSync, chmodSync } from "node:fs"
import { randomUUID } from "node:crypto"

export default function (pi: ExtensionAPI) {
  const epoch = randomUUID()
  const pid = process.pid
  const birth = readFileSync("/proc/self/stat", "utf8").split(") ").at(-1)!.split(" ")[19]
  let started: Readonly<{ sessionID: string; file?: string; leaf: string | null }> | undefined
  const record = (kind: string, value: object = {}) => appendFileSync("/evidence/plugin.jsonl",
    JSON.stringify({ kind, epoch, pid, birth, cwd: process.cwd(), ...value }) + "\n")
  record("factory")
  pi.on("session_start", (event, ctx) => {
    started = Object.freeze({ sessionID: ctx.sessionManager.getSessionId(),
      file: ctx.sessionManager.getSessionFile(), leaf: ctx.sessionManager.getLeafId() })
    let guardOk = false
    try { pi.getSessionName(); guardOk = true } catch {}
    record("start", { reason: event.reason, previousFile: event.previousSessionFile,
      native: started, nativeGuardOk: guardOk, idle: ctx.isIdle(), pending: ctx.hasPendingMessages() })
  })
  pi.on("agent_end", (_event, ctx) => {
    const native = { sessionID: ctx.sessionManager.getSessionId(), file: ctx.sessionManager.getSessionFile(),
      leaf: ctx.sessionManager.getLeafId() }
    record("agent-end", { native })
    if (!existsSync("/evidence/original-session.json")) {
      if (!native.file || !existsSync(native.file)) throw new Error("expected generated native file")
      writeFileSync("/evidence/original-session.json", JSON.stringify(native))
      chmodSync("/evidence/original-session.json", 0o600)
    }
  })
  pi.on("session_shutdown", (event) => {
    const expected = Object.freeze({ epoch, pid, birth, ...started })
    record("shutdown", { reason: event.reason, targetFile: event.targetSessionFile, expected })
    if (event.reason === "quit") return
    const gate = "/tmp/task014-old-gate-" + epoch
    record("old-probe-wait", { expected, gate })
    // Freeze before any wait. This callback never reads a newer descriptor/label.
    setTimeout(async () => {
      const deadline = Date.now() + 50000
      while (!existsSync(gate) && Date.now() < deadline) await new Promise(resolve => setTimeout(resolve, 30))
      let threw = false
      let stale = false
      try { pi.getSessionName() } catch (error) {
        threw = true
        stale = error instanceof Error && error.message.includes("stale after session replacement or reload")
      }
      record("old-probe-result", { expected, nativeGuardThrew: threw, nativeGuardStale: stale, gateReleased: existsSync(gate) })
    }, 0)
  })
  pi.registerCommand("gh-new", { description: "private native lifecycle probe", handler: async (_args, ctx) => {
    record("command", { name: "new", expected: started })
    const result = await ctx.newSession()
    record("command-result", { name: "new", cancelled: result.cancelled })
  } })
  pi.registerCommand("gh-return", { description: "private return to generated source session", handler: async (_args, ctx) => {
    const original = JSON.parse(readFileSync("/evidence/original-session.json", "utf8"))
    record("command", { name: "return", expected: started, originalSessionID: original.sessionID })
    const result = await ctx.switchSession(original.file)
    record("command-result", { name: "return", cancelled: result.cancelled })
  } })
}
