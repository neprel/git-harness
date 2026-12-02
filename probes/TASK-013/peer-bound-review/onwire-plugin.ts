// Test-only public route/closure observer. No lease files or register/stop calls.
import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createRoot } from "solid-js"
import { appendFileSync, readFileSync, readlinkSync, mkdtempSync, chmodSync, lstatSync, unlinkSync, rmdirSync } from "node:fs"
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
    let disposed = false
    const known = new Map<string, string>()
    let reviewFirstAck: any
    const directory = mkdtempSync("/tmp/task013-peer-")
    chmodSync(directory, 0o700)
    const endpoint = directory + "/view.sock"
    const pending: Array<() => void> = []
    const NATIVE_SHA = "371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671"
    const peer = Object.freeze({ pid: process.pid, uid: process.getuid!(), gid: process.getgid!(), birth,
      namespace: readlinkSync("/proc/self/ns/pid"), exe_sha256: NATIVE_SHA })
    const listener = Bun.listen<{ bytes: Buffer }>({ unix: endpoint, socket: {
      open(socket) { socket.data = { bytes: Buffer.alloc(0) } },
      data(socket, chunk) {
        socket.data.bytes = Buffer.concat([socket.data.bytes, chunk])
        const bytes = socket.data.bytes
        if (bytes.length > 2048) { socket.end(); return }
        if (!bytes.includes(10)) return
        if (bytes.at(-1) !== 10 || bytes.filter((c) => c === 10).length !== 1) { socket.end(); return }
        let request: any
        try {
          const raw = bytes.subarray(0, -1).toString("utf8")
          request = JSON.parse(raw)
          if (JSON.stringify(request) !== raw || !request ||
              Object.keys(request).sort().join(",") !== "challenge,expected" ||
              typeof request.challenge !== "string" || request.challenge.length > 100 ||
              !request.expected || Object.keys(request.expected).sort().join(",") !== "sessionID,token,view" ||
              ["view", "token", "sessionID"].some((key) => typeof request.expected[key] !== "string"))
            throw new Error("invalid frame")
        } catch { socket.end(); return }
        const expected = Object.freeze({ ...request.expected })
        const route = context.ui.router.current()
        const recognized = expected.view === nonce && known.get(expected.token) === expected.sessionID
        const matches = !disposed && current?.token === expected.token &&
          current?.sessionID === expected.sessionID && route.type === "session" && route.sessionID === expected.sessionID
        const state = recognized ? (matches ? "current" : "revoked") : "unknown"
        if (request.challenge.startsWith("hold-")) return // private timeout negative control
        if (request.challenge.startsWith("oversize-")) { socket.end("x".repeat(5000) + "\n"); return }
        if (request.challenge.startsWith("malformed-")) { socket.end("{\n"); return }
        const ack = { challenge: request.challenge, expected, state }
        if (request.challenge.startsWith("review-replay-")) { socket.end(JSON.stringify(reviewFirstAck) + "\n"); return }
        if (request.challenge.startsWith("review-mismatch-")) { socket.end(JSON.stringify({ ...ack, expected: { ...expected, token: "foreign-token" } }) + "\n"); return }
        if (request.challenge.startsWith("review-old-expected-")) { socket.end(JSON.stringify({ ...ack, expected: reviewFirstAck.expected }) + "\n"); return }
        if (request.challenge.startsWith("review-duplicate-")) { socket.end('{"challenge":"foreign",' + JSON.stringify(ack).slice(1) + "\n"); return }
        if (!reviewFirstAck && state === "current") reviewFirstAck = ack
        socket.end(JSON.stringify(ack) + "\n")
      },
    } })
    chmodSync(endpoint, 0o600)
    const ownedSocket = lstatSync(endpoint)
    record("proof-endpoint", { endpoint, peer, view: nonce })
    const captured = (activation: Activation) => Object.freeze({ endpoint, ...peer, view: nonce, ...activation })
    const ended = (activation: Activation, reason: string) => {
      const expected = captured(activation) // frozen before any deferred callback gate
      record("activation-end", { expected: activation, immutableWitness: expected, reason })
      pending.push(async () => {
        const challenge = randomUUID()
        const child = Bun.spawn(["/usr/local/bin/python", "/tmp/peer_client.py", JSON.stringify(expected), challenge],
          { stdout: "pipe", stderr: "pipe" })
        const acknowledgement = await new Response(child.stdout).json()
        const exit = await child.exited
        record("delayed-old-end", { expected: activation, immutableWitness: expected, current,
          acknowledgement, helperExit: exit, challenge, attemptedLabel: current?.token,
          permitted: acknowledgement.state === "current" })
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
          record("activation-start", { activation: current, witness: captured(current) })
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
      listener.stop(true)
      try {
        const actual = lstatSync(endpoint)
        if (actual.dev === ownedSocket.dev && actual.ino === ownedSocket.ino) unlinkSync(endpoint)
      } catch (error: any) { if (error.code !== "ENOENT") throw error }
      rmdirSync(directory)
      if (returnTimer) clearTimeout(returnTimer)
      stopRoot()
      stopEvents()
      record("cleanup-end")
    }
  },
})
