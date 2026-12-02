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
    let original: string | undefined
    let originalEntries = 0
    let returned = false
    let returnTimer: ReturnType<typeof setTimeout> | undefined
    const stopEvents = context.data.on("session.execution.succeeded", (event) => {
      record("succeeded", { sessionID: event.data.sessionID })
      if (original && event.data.sessionID !== original && !returned) {
        returned = true
        returnTimer = setTimeout(() => {
          record("native-router-return", { original })
          context.ui.router.navigate({ type: "session", sessionID: original! })
        }, 500)
      }
    })
    type Activation = Readonly<{ token: string; sessionID: string }>
    let current: Activation | undefined
    let key: string | undefined
    const known = new Map<string, string>()
    let disposed = false
    // A request can only ask about its exact captured witness. Never enumerate
    // or return a current token. Unavailability is unknown, never proof of death.
    const proof = Bun.serve({ hostname: "127.0.0.1", port: 0,
      async fetch(request) {
        if (request.method !== "POST" || new URL(request.url).pathname !== "/proof")
          return new Response("", { status: 404 })
        let expected: { view?: string; token?: string; sessionID?: string }
        try { expected = await request.json() } catch { return Response.json({ state: "unknown" }) }
        if (!expected || expected.view !== nonce || typeof expected.token !== "string" ||
          typeof expected.sessionID !== "string" || !known.has(expected.token) ||
          known.get(expected.token) !== expected.sessionID)
          return Response.json({ state: "unknown" })
        const route = context.ui.router.current()
        const matches = !disposed && current?.token === expected.token &&
          current?.sessionID === expected.sessionID && route.type === "session" &&
          route.sessionID === expected.sessionID
        return Response.json({ state: matches ? "current" : "revoked" })
      },
    })
    record("proof-endpoint", { url: proof.url.toString(), view: nonce })
    const pending: Array<() => void> = []
    const ended = (captured: Activation, reason: string) => {
      record("activation-end", { expected: captured, reason })
      // An actual route handler captures its immutable old token before waiting.
      pending.push(async () => {
        const expected = Object.freeze({ view: nonce, ...captured })
        const response = await fetch(new URL("/proof", proof.url), {
          method: "POST", body: JSON.stringify(expected),
        })
        const result = await response.json()
        // The recorded candidate label is only a test label, not a registration.
        const attemptedLabel = current?.token
        record("delayed-old-end", { expected: captured, current,
          proof: result, attemptedLabel, permitted: result.state === "current" })
      })
    }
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
          known.set(current.token, current.sessionID)
          record("activation-start", { activation: current })
          if (route.sessionID === original && ++originalEntries === 2) {
            queueMicrotask(() => pending.splice(0).forEach((callback) => callback()))
          }
        }
      })
      return dispose
    })
    return () => {
      record("cleanup-begin", { route: context.ui.router.current() })
      if (current) ended(current, "plugin-cleanup")
      disposed = true
      current = undefined
      proof.stop(true)
      if (returnTimer) clearTimeout(returnTimer)
      stopRoot()
      stopEvents()
      record("cleanup-end")
    }
  },
})
