// Test-only public route/closure observer. No lease files or register/stop calls.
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
        cwd: process.cwd(), version: context.app.version, ...value }) + "\n")
    record("setup", { location: context.location })
    const info = await context.client.server.info()
    record("server-info", { server: { pid: info.pid, version: info.version, urls: info.urls } })
    const stopEvents = context.data.on("session.execution.succeeded", (event) => record("succeeded", { sessionID: event.data.sessionID }))
    type Activation = Readonly<{ token: string; sessionID: string }>
    let current: Activation | undefined
    let original: string | undefined
    let key: string | undefined
    const pending: Array<() => void> = []
    const ended = (captured: Activation, reason: string) => {
      record("activation-end", { expected: captured, reason })
      // An actual route handler captures its immutable old token before waiting.
      pending.push(() => record("delayed-old-end", { expected: captured, current }))
    }
    context.keymap.layer(() => ({ commands: [
      { id: "task013.return", title: "Return to original test session", palette: true, slash: { name: "task013-return" },
        run: () => { record("return-command", { original }); if (original) context.ui.router.navigate({ type: "session", sessionID: original }) } },
      { id: "task013.release", title: "Release old test callbacks", palette: true, slash: { name: "task013-release" },
        run: () => { record("release-command"); pending.splice(0).forEach((callback) => callback()) } },
    ] }))
    const stopRoot = createRoot((dispose) => {
      createEffect(() => {
        const route = context.ui.router.current()
        const next = route.type === "session" ? route.sessionID : route.type
        if (key === next) return
        if (current) ended(current, "route-change")
        current = undefined
        key = next
        record("route", { route })
        if (route.type === "session") {
          original ??= route.sessionID
          current = Object.freeze({ token: randomUUID(), sessionID: route.sessionID })
          record("activation-start", { activation: current })
        }
      })
      return dispose
    })
    return () => {
      record("cleanup-begin", { route: context.ui.router.current() })
      if (current) ended(current, "plugin-cleanup")
      current = undefined
      stopRoot()
      stopEvents()
      record("cleanup-end")
    }
  },
})
