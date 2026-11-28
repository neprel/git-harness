// Test-only native public API observer; no registration, transport or authority.
import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createRoot } from "solid-js"
import { appendFileSync, readFileSync } from "node:fs"
import { randomUUID } from "node:crypto"

export default Plugin.define({
  id: "git-harness.task013-recorder",
  async setup(context) {
    const nonce = randomUUID()
    const birth = readFileSync("/proc/self/stat", "utf8").split(") ").at(-1)!.split(" ")[19]
    const record = (kind: string, value: object = {}) => appendFileSync(
      "/evidence/plugin.jsonl", JSON.stringify({ kind, nonce, pid: process.pid, birth,
        cwd: process.cwd(), version: context.app.version, monotonic: String(process.hrtime.bigint()), ...value }) + "\n")
    record("setup", { location: context.location, nativeSessionEnvironment: process.env.OPENCODE_SESSION_ID ?? null })
    const info = await context.client.server.info()
    record("server-info", { server: { pid: info.pid, version: info.version, urls: info.urls } })
    const stopEvents = context.data.on("session.execution.succeeded", (event) => record("succeeded", { sessionID: event.data.sessionID }))
    const stopRoot = createRoot((dispose) => {
      createEffect(() => {
        const route = context.ui.router.current()
        record("route", { route })
      })
      return dispose
    })
    return () => {
      record("cleanup-begin", { route: context.ui.router.current() })
      stopRoot()
      stopEvents()
      record("cleanup-end")
    }
  },
})
