// Native TUI/Core bridge. The owning adapter installs this packaged resource.
import { createEffect, createRoot } from "solid-js"
import { randomUUID } from "node:crypto"
import { realpathSync, mkdtempSync, chmodSync, lstatSync, unlinkSync, rmdirSync } from "node:fs"
import type { Plugin } from "@opencode/plugin/tui"

function frozen<T>(value: T): T {
  if (value && typeof value === "object" && !Object.isFrozen(value)) {
    for (const child of Object.values(value)) frozen(child)
    Object.freeze(value)
  }
  return value
}

type Enrollment = { transaction_id: string; owner: { key: any; agent_id: string; runtime_id: string }; responder: any }
type Receipt = { descriptor: any; enrollment: Enrollment }
type Activation = { token: string; session_id: string; retired: boolean; unresolved: Set<string>; key?: any; enrollment?: Enrollment; receipt?: Receipt }
type RootView = { kind: "ended" } | { kind: "unknown" } | { kind: "root"; sessionID: string }
type Options = {
  target: string
  launchDirectory: string
  helper: readonly string[]
  environment?: Record<string, string | undefined>
  observe?: (event: string, value: any) => void
}

export function registration(context: Plugin.Context, options: Options) {
  const launch = realpathSync(options.launchDirectory)
  if (context.app.version !== "2.0.23" || !context.location ||
      realpathSync(context.location.directory) !== launch)
    throw Error("unverified OpenCode version or launch context")
  const target = options.target
  const environment = { ...(options.environment ?? process.env) }
  const setup = randomUUID()
  const directory = mkdtempSync("/tmp/gh-opencode-")
  chmodSync(directory, 0o700)
  const endpoint = directory + "/view.sock"
  const backendInfo = context.client.server.info().then((info) =>
    info.version === "2.0.23" && info.pid > 0 && info.urls.length ? frozen(info) : undefined,
    () => undefined)
  let responderIdentity: string | undefined
  const known = new Map<string, Activation>()
  let current: Activation | undefined
  let disposed = false
  let chain = Promise.resolve()
  const observe = options.observe ?? (() => {})
  const same = (a: any, b: any) => JSON.stringify(a) === JSON.stringify(b)
  const captured = (a: Activation) => ({ target, launch_directory: launch, pid: process.pid,
    setup, endpoint, token: a.token, session_id: a.session_id })
  const rootOf = (sessionID: string): RootView => {
    const seen = new Set<string>()
    let sid = sessionID
    try {
      for (let depth = 0; depth < 128; depth++) {
        if (typeof sid !== "string" || !sid || seen.has(sid)) return { kind: "unknown" }
        seen.add(sid)
        const info = context.data.session.get(sid)
        if (!info || info.id !== sid) return { kind: "unknown" }
        if (info.parentID === undefined) return { kind: "root", sessionID: sid }
        if (typeof info.parentID !== "string" || !info.parentID) return { kind: "unknown" }
        sid = info.parentID
      }
    } catch { return { kind: "unknown" } }
    return { kind: "unknown" }
  }
  const rootView = (): RootView => {
    const route = context.ui.router.current()
    if (route.type !== "session") return { kind: "ended" }
    const view = rootOf(route.sessionID)
    if (view.kind === "unknown" && current && !current.retired)
      current.unresolved.add(route.sessionID)
    return view
  }
  const continuity = (a: Activation) => {
    let unknown = false
    for (const sid of a.unresolved) {
      const view = rootOf(sid)
      if (view.kind !== "root") { unknown = true; continue }
      if (view.sessionID !== a.session_id) return "revoked"
      a.unresolved.delete(sid)
    }
    return unknown ? "unknown" : "current"
  }
  const isCurrent = (a: Activation) => {
    const view = rootView()
    return endpointCurrent() && !a.retired && current === a && view.kind === "root" &&
      view.sessionID === a.session_id && continuity(a) === "current"
  }
  const viewState = (a: Activation) => {
    if (!endpointCurrent()) return "unknown"
    if (a.retired) return "revoked"
    const view = rootView()
    if (view.kind === "unknown") return "unknown"
    return current === a && view.kind === "root" && view.sessionID === a.session_id ? continuity(a) : "revoked"
  }
  const matches = (key: any, a: Activation) => key && key.target === target &&
    key.launch_directory === launch && key.harness === "opencode" &&
    key.session_id === a.session_id && key.token === a.token && key.process?.pid === process.pid

  let connections = 0
  const listener = Bun.listen<{ bytes: Buffer; timer: ReturnType<typeof setTimeout> }>({
    unix: endpoint,
    socket: {
      open(socket) {
        if (connections >= 4) { socket.end(); return }
        connections++
        socket.data = { bytes: Buffer.alloc(0), timer: setTimeout(() => socket.end(), 2000) }
      },
      data(socket, chunk) {
        if (!socket.data) return
        socket.data.bytes = Buffer.concat([socket.data.bytes, chunk])
        const bytes = socket.data.bytes
        if (bytes.length > 65536) { socket.end(); return }
        if (!bytes.includes(10)) return
        try {
          if (bytes.at(-1) !== 10 || bytes.filter((value) => value === 10).length !== 1) throw Error()
          const raw = bytes.subarray(0, -1).toString("utf8")
          const request = JSON.parse(raw)
          if (JSON.stringify(request) !== raw ||
              Object.keys(request).sort().join(",") !== "challenge,enrollment,operation" ||
              request.operation !== "verify" || typeof request.challenge !== "string" ||
              request.challenge.length > 100) throw Error()
          const view = known.get(request.enrollment?.owner?.key?.token)
          const exact = view?.enrollment && same(view.enrollment, request.enrollment)
          const state = exact ? viewState(view!) : "unknown"
          socket.end(JSON.stringify({ challenge: request.challenge, enrollment: request.enrollment, state }) + "\n")
        } catch { socket.end() }
      },
      close(socket) {
        if (socket.data) { clearTimeout(socket.data.timer); connections-- }
      },
    },
  })
  chmodSync(endpoint, 0o600)
  const ownedSocket = lstatSync(endpoint)
  const endpointCurrent = () => {
    if (disposed) return false
    try {
      const actual = lstatSync(endpoint)
      return actual.dev === ownedSocket.dev && actual.ino === ownedSocket.ino &&
        actual.mode === ownedSocket.mode && actual.uid === ownedSocket.uid
    } catch { return false }
  }

  async function helper(a: Activation, operation: "init" | "cleanup", enrolled?: Enrollment) {
    if (disposed) throw Error("OpenCode registration disposed")
    let startupTimer: ReturnType<typeof setTimeout> | undefined
    const backend = await Promise.race([backendInfo, new Promise<undefined>((resolve) => {
      startupTimer = setTimeout(() => resolve(undefined), 5000)
    })]).finally(() => clearTimeout(startupTimer))
    if (!backend || disposed) throw Error("native backend context unavailable")
    const matchesResponder = (identity: string) => {
      try {
        const value = JSON.parse(identity)
        const origin = value.origin
        const format = value.version === 1 || (value.version === 2 && origin?.version === 1 &&
          origin.mode === "managed" && typeof origin.service_file === "string" && origin.service_file.startsWith("/") &&
          typeof origin.database === "string" && (origin.database === ":memory:" || origin.database.startsWith("/")))
        return format && value.setup === setup && value.endpoint === endpoint &&
          value.backend?.pid === backend.pid && value.url === backend.urls[0] &&
          Number.isFinite(value.backend?.created_at) && value.backend.created_at > 0
      } catch { return false }
    }
    const child = Bun.spawn([...options.helper], { stdin: "pipe", stdout: "pipe", stderr: "pipe", cwd: launch, env: environment })
    const timer = setTimeout(() => child.kill(), 10000)
    const errorText = new Response(child.stderr).text()
    let receipt: Receipt | undefined
    let result: any
    try {
      child.stdin.write(JSON.stringify({ operation, context: { ...captured(a), backend_pid: backend.pid, url: backend.urls[0] }, ...(enrolled ? { enrollment: enrolled } : {}) }) + "\n")
      await child.stdin.flush()
      const reader = child.stdout.getReader()
      let bytes = ""
      let count = 0
      while (true) {
        const chunk = await reader.read()
        if (chunk.done) break
        bytes += new TextDecoder().decode(chunk.value)
        if (bytes.length > 65536) throw Error("OpenCode helper frame exceeds limit")
        while (bytes.includes("\n")) {
          if (++count > 32) throw Error("OpenCode helper request limit")
          const end = bytes.indexOf("\n")
          const message = JSON.parse(bytes.slice(0, end))
          bytes = bytes.slice(end + 1)
          if (message.operation === "error") throw Error(message.reason)
          if (message.operation === "result") {
            if (operation === "init") {
              receipt = message.receipt
              if (!receipt || !a.enrollment || !same(receipt.enrollment, a.enrollment) ||
                  receipt.descriptor.agent_id !== a.enrollment.owner.agent_id)
                throw Error("OpenCode helper receipt differs from captured enrollment")
              a.receipt = frozen(receipt)
            }
            result = message
            continue
          }
          const request = message.request
          let reply: any
          if (message.operation === "authorize") {
            const invocation = request.invocation
            const valid = matches(invocation.key, a) && matchesResponder(invocation.responder.identity) &&
              invocation.responder.process.pid === process.pid && isCurrent(a)
            if (valid && !responderIdentity) responderIdentity = invocation.responder.identity
            if (valid && !a.key) a.key = frozen(invocation.key)
            reply = { challenge: request.challenge, verified: valid && responderIdentity === invocation.responder.identity && same(a.key, invocation.key) }
          } else if (message.operation === "enroll" || message.operation === "verify") {
            const enrollment = request.enrollment as Enrollment
            const view = known.get(enrollment.owner.key.token)
            const recognized = view && matches(enrollment.owner.key, view) &&
              same(view.key, enrollment.owner.key) && enrollment.responder.identity === responderIdentity
            if (message.operation === "enroll" && recognized && isCurrent(view!) && !view!.enrollment)
              view!.enrollment = frozen(enrollment)
            const exact = recognized && same(view!.enrollment, enrollment)
            reply = { challenge: request.challenge, enrollment,
              state: exact ? viewState(view!) : "unknown" }
          } else throw Error("unknown OpenCode helper request")
          child.stdin.write(JSON.stringify(reply) + "\n")
          await child.stdin.flush()
        }
      }
      if (bytes || await child.exited !== 0 || !result) throw Error("OpenCode helper did not complete")
      observe(operation, { activation: captured(a), receipt, result,
        ...(operation === "init" ? { cleanup: capturedCleanup(a) } : {}),
      })
      return receipt
    } finally {
      clearTimeout(timer)
      child.stdin.end()
      child.kill()
      await child.exited
      const diagnostics = await errorText
      if (diagnostics) console.error(diagnostics.trim())
    }
  }

  function enqueue(a: Activation, operation: "init" | "cleanup", enrolled?: Enrollment) {
    const work = chain.then(() => helper(a, operation, enrolled))
    chain = work.then(() => {}, (error) => observe("refused", { operation, reason: String(error) }))
    return work
  }
  function capturedCleanup(a?: Activation) {
    const enrolled = a?.receipt?.enrollment
    return () => a && enrolled ? enqueue(a, "cleanup", enrolled) : Promise.reject(Error("no enrolled activation"))
  }
  function retireCleanup(a: Activation) {
    // Finish this activation's owned init first; never select a later current view.
    const work = chain.then(() => {
      const enrolled = a.receipt?.enrollment
      return enrolled ? helper(a, "cleanup", enrolled) : undefined
    })
    chain = work.then(() => {}, (error) => observe("refused", { operation: "cleanup", reason: String(error) }))
  }
  const stopRoot = createRoot((dispose) => {
    createEffect(() => {
      const view = rootView()
      if (view.kind === "unknown") return
      const sid = view.kind === "root" ? view.sessionID : undefined
      if (sid === current?.session_id && current && continuity(current) !== "revoked") return
      if (current) {
        current.retired = true
        observe("retired", { activation: captured(current), enrollment: current.enrollment })
        retireCleanup(current)
      }
      current = undefined
      if (!sid || disposed || known.size >= 128) return
      current = { session_id: sid, token: randomUUID(), retired: false, unresolved: new Set() }
      known.set(current.token, current)
      observe("activation", captured(current))
      void enqueue(current, "init").catch(() => {})
    })
    return dispose
  })
  return {
    repeat: () => current ? enqueue(current, "init") : Promise.reject(Error("no current session")),
    // Capture before any caller delay; never resolve today's owner for an old callback.
    captureCleanup: () => capturedCleanup(current),
    settled: () => chain,
    dispose: () => {
      if (disposed) return
      if (current) current.retired = true
      disposed = true
      current = undefined
      stopRoot()
      listener.stop(true)
      try {
        const actual = lstatSync(endpoint)
        if (actual.dev === ownedSocket.dev && actual.ino === ownedSocket.ino) unlinkSync(endpoint)
      } catch (error: any) { if (error.code !== "ENOENT") throw error }
      try { rmdirSync(directory) } catch (error: any) {
        if (error.code !== "ENOENT" && error.code !== "ENOTEMPTY") throw error
      }
      // Native quit ordering is not verified. No asynchronous cleanup claim.
    },
  }
}
