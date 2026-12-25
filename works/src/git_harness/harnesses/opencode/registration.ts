// Native selected-root observation and captured-label lifecycle bridge.
import { createEffect, createRoot } from "solid-js"
import { realpathSync, mkdtempSync, chmodSync, unlinkSync, rmdirSync } from "node:fs"
import type { Plugin } from "@opencode/plugin/tui"

function frozen<T>(value: T): T {
  if (value && typeof value === "object" && !Object.isFrozen(value)) {
    for (const child of Object.values(value)) frozen(child)
    Object.freeze(value)
  }
  return value
}

type RootView = { kind: "ended" } | { kind: "unknown" } | { kind: "root"; sessionID: string }
type Receipt = { descriptor: any; owner: { agent_id: string; generation?: string; process: { pid: number; created_at: number } } }
type View = { session_id: string; transitioned: boolean; receipt?: Receipt }
type Options = {
  target: string
  launchDirectory: string
  helper: readonly string[]
  environment?: Record<string, string | undefined>
  observe?: (event: string, value: any) => void
}

export function registration(context: Plugin.Context, options: Options) {
  const launch = realpathSync(options.launchDirectory)
  if (!context.location || realpathSync(context.location.directory) !== launch)
    throw Error("OpenCode launch context differs")
  const target = options.target
  const environment = { ...(options.environment ?? process.env) }
  const directory = mkdtempSync("/tmp/gh-opencode-")
  chmodSync(directory, 0o700)
  const endpoint = directory + "/view.sock"
  const backendInfo = context.client.server.info().then((info) =>
    info.pid > 0 && info.urls.length ? info : undefined, () => undefined)
  let current: View | undefined
  let lastReceipt: Receipt | undefined
  let disposed = false
  let chain = Promise.resolve()
  const observe = options.observe ?? (() => {})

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
    try {
      const route = context.ui.router.current()
      if (!route || typeof route.type !== "string") return { kind: "unknown" }
      return route.type === "session" ? rootOf(route.sessionID) : { kind: "ended" }
    } catch { return { kind: "unknown" } }
  }

  let connections = 0
  const listener = Bun.listen<{ bytes: Buffer; used: boolean; timer: ReturnType<typeof setTimeout> }>({
    unix: endpoint,
    socket: {
      open(socket) {
        if (connections >= 4) { socket.end(); return }
        connections++
        socket.data = { bytes: Buffer.alloc(0), used: false, timer: setTimeout(() => socket.end(), 2000) }
      },
      async data(socket, chunk) {
        if (!socket.data || socket.data.used) return
        socket.data.bytes = Buffer.concat([socket.data.bytes, chunk])
        const bytes = socket.data.bytes
        if (bytes.length > 65536) { socket.end(); return }
        if (!bytes.includes(10)) return
        socket.data.used = true
        try {
          const request = JSON.parse(bytes.toString("utf8"))
          if (request.operation !== "current") throw Error("unknown operation")
          const backend = await context.client.server.info()
          if (!backend || backend.pid <= 0 || !backend.urls.length) throw Error("backend unavailable")
          const view: RootView = disposed ? { kind: "unknown" } : rootView()
          socket.end(JSON.stringify({ state: view.kind,
            ...(view.kind === "root" ? { session_id: view.sessionID } : {}),
            pid: process.pid, cwd: launch, target, backend_pid: backend.pid, url: backend.urls[0] }) + "\n")
        } catch { socket.end() }
      },
      close(socket) {
        if (socket.data) { clearTimeout(socket.data.timer); connections-- }
      },
    },
  })
  chmodSync(endpoint, 0o600)

  async function helper(view: View, operation: "init" | "cleanup", receipt?: Receipt) {
    if (disposed) throw Error("OpenCode registration disposed")
    if (operation === "init") {
      const actual = rootView()
      if (current !== view || actual.kind !== "root" || actual.sessionID !== view.session_id)
        throw Error("OpenCode root changed before init")
    }
    let startupTimer: ReturnType<typeof setTimeout> | undefined
    const backend = await Promise.race([backendInfo, new Promise<undefined>((resolve) => {
      startupTimer = setTimeout(() => resolve(undefined), 5000)
    })]).finally(() => clearTimeout(startupTimer))
    if (!backend || disposed) throw Error("native backend context unavailable")
    const child = Bun.spawn([...options.helper], { stdin: "pipe", stdout: "pipe", stderr: "pipe", cwd: launch, env: environment })
    const timer = setTimeout(() => child.kill(), 10000)
    const errorText = new Response(child.stderr).text()
    try {
      const captured = { target, launch_directory: launch, pid: process.pid,
        endpoint, session_id: view.session_id, backend_pid: backend.pid, url: backend.urls[0] }
      child.stdin.write(JSON.stringify({ operation, context: captured,
        ...(receipt ? { receipt } : {}),
        ...(operation === "init" && view.transitioned && lastReceipt ? { retired_owner: lastReceipt.owner } : {}),
      }) + "\n")
      await child.stdin.flush()
      const reader = child.stdout.getReader()
      let bytes = ""
      while (true) {
        const chunk = await reader.read()
        if (chunk.done) break
        bytes += new TextDecoder().decode(chunk.value)
        if (bytes.length > 65536) throw Error("OpenCode helper frame exceeds limit")
      }
      const result = JSON.parse(bytes)
      if (await child.exited !== 0 || result.operation !== "result")
        throw Error(result.reason ?? "OpenCode helper failed")
      if (operation === "init") {
        const captured = result.receipt as Receipt
        if (!captured || captured.descriptor?.harness !== "opencode" ||
            captured.descriptor?.opencode?.session_id !== view.session_id ||
            captured.owner?.agent_id !== captured.descriptor.agent_id ||
            captured.owner?.process?.pid !== process.pid)
          throw Error("OpenCode helper returned a different session")
        view.receipt = frozen(captured)
        lastReceipt = view.receipt
        view.transitioned = false
      }
      observe(operation, { receipt: view.receipt, result,
        ...(operation === "init" ? { cleanup: capturedCleanup(view) } : {}) })
      return view.receipt
    } finally {
      clearTimeout(timer)
      try { child.stdin.end() } catch {}
      child.kill()
      await child.exited
      const diagnostics = await errorText
      if (diagnostics) console.error(diagnostics.trim())
    }
  }

  function enqueue(view: View, operation: "init" | "cleanup", receipt?: Receipt) {
    const work = chain.then(() => helper(view, operation, receipt))
    chain = work.then(() => {}, (error) => observe("refused", { operation, reason: String(error) }))
    return work
  }
  function capturedCleanup(view?: View) {
    const receipt = view?.receipt
    return () => view && receipt ? enqueue(view, "cleanup", receipt) : Promise.resolve()
  }
  const stopRoot = createRoot((dispose) => {
    createEffect(() => {
      const view = rootView()
      if (view.kind === "unknown") return
      const sid = view.kind === "root" ? view.sessionID : undefined
      if (sid === current?.session_id) return
      const prior = current
      if (prior) {
        const cleanup = chain.then(() => prior.receipt ? helper(prior, "cleanup", prior.receipt) : undefined)
        chain = cleanup.then(() => {}, (error) => observe("refused", { operation: "cleanup", reason: String(error) }))
      }
      current = sid ? { session_id: sid, transitioned: prior !== undefined || lastReceipt !== undefined } : undefined
      if (current && !disposed) void enqueue(current, "init").catch(() => {})
    })
    return dispose
  })
  return {
    repeat: () => current ? enqueue(current, "init") : Promise.reject(Error("no current session")),
    captureCleanup: () => capturedCleanup(current),
    settled: () => chain,
    dispose: () => {
      if (disposed) return
      disposed = true
      current = undefined
      stopRoot()
      listener.stop(true)
      try { unlinkSync(endpoint) } catch (error: any) { if (error.code !== "ENOENT") throw error }
      try { rmdirSync(directory) } catch (error: any) {
        if (error.code !== "ENOENT" && error.code !== "ENOTEMPTY") throw error
      }
      // Native quit ordering remains a scoped mode limit, never a false cleanup claim.
    },
  }
}
