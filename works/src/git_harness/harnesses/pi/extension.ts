// git-harness:managed-pi:v1
import { type ExtensionAPI, type ExtensionContext, getAgentDir } from "@earendil-works/pi-coding-agent"
import * as sdk from "@earendil-works/pi-coding-agent"
import { createServer, type Server, type Socket } from "node:net"
import { spawn } from "node:child_process"
import { chmodSync, closeSync, constants, fstatSync, lstatSync, mkdirSync, openSync, readSync, realpathSync, rmdirSync } from "node:fs"
import { dirname, join, resolve } from "node:path"
import { fileURLToPath } from "node:url"
import { TextDecoder } from "node:util"

const helper: readonly string[] = __GIT_HARNESS_HELPER__
const MAX_FRAME = 65536
const FRAME_MS = 2000
const HELPER_MS = 5000
const failureCodes = new Set(["native_context", "native_mode", "native_parent", "native_command",
  "native_route", "native_resource", "native_changed", "native_build", "native_operation", "native_publication", "helper_failed"])
const extension = realpathSync(fileURLToPath(import.meta.url))
const clientEntry = realpathSync(process.argv[1])
const clientExecutable = realpathSync(process.execPath)
const clientVersion = typeof (sdk as any).VERSION === "string" ? (sdk as any).VERSION : null
// Retain only this resource selection, never full argv or possible API keys.
const explicitExtension = process.argv.some((arg, index) => {
  if (arg !== "-e" && arg !== "--extension") return false
  try { return realpathSync(resolve(process.argv[index + 1])) === extension }
  catch { return false }
})

type Native = {
  client_entry: string; client_executable: string; explicit_extension: boolean; mode: "tui";
  client_version: string | null; pid: number; session_id: string; launch_directory: string;
  agent_directory: string; session_directory: string; session_file: string;
  leaf_id: string | null; idle: boolean; pending: boolean; closing: boolean
}
type Scope = {
  ctx: ExtensionContext; sid: string; file: string; launch: string;
  directory: string; endpoint: string; server: Server; inode?: bigint;
  active: boolean; closing: boolean; target?: string; origin?: Native;
  connections: Set<Socket>
}

function canonicalPath(value: string): string {
  let path = resolve(value)
  const missing: string[] = []
  for (;;) {
    try { return join(realpathSync(path), ...missing) }
    catch (error) {
      if (!(error instanceof Error) || !("code" in error) || error.code !== "ENOENT") throw error
      // Only absent native SDK path components may be deferred. A dangling
      // symlink or an existing inaccessible/non-directory entry must refuse.
      try { lstatSync(path) }
      catch (absent) {
        if (!(absent instanceof Error) || !("code" in absent) || absent.code !== "ENOENT") throw absent
        const parent = dirname(path)
        if (parent === path) throw error
        missing.unshift(path.slice(parent.length).replace(/^\//, ""))
        path = parent
        continue
      }
      throw error
    }
  }
}
function privateDirectory(value: unknown): string {
  const prefix = realpathSync("/tmp") + "/gh-pi-" + process.getuid!() + "-" + process.pid + "-"
  if (typeof value !== "string" || !value.startsWith(prefix) ||
      !/^[0-9]+$/.test(value.slice(prefix.length))) throw Error("native_resource")
  try { mkdirSync(value, { mode: 0o700 }) }
  catch (error) { if (!(error instanceof Error) || !("code" in error) || error.code !== "EEXIST") throw error }
  const node = lstatSync(value)
  if (!node.isDirectory() || node.uid !== process.getuid!() ||
      (node.mode & 0o777) !== 0o700 || realpathSync(value) !== value) throw Error("native_resource")
  return value
}

const canonicalFile = (value: string) => join(canonicalPath(dirname(value)), resolve(value).split("/").at(-1)!)
const warn = (reason: string) => console.error("git-harness Pi: " + reason)

function helperDiagnostic(value: unknown): number[] | undefined {
  if (!Array.isArray(value) || value.length !== 6 || !value.every(Number.isInteger) ||
      value.some(item => item < 0)) return
  if (value[0] > 3 || value[1] > 13 || value[2] > 11 || value[3] > 999999 ||
      value[4] > 11 || value[5] > 999999) return
  return value
}

function invoke(mode: "prepare" | "register", value: any, cwd: string): Promise<any> {
  return new Promise((accept, reject) => {
    const child = spawn(helper[0], [...helper.slice(1), mode], { cwd, env: { ...process.env }, stdio: ["pipe", "pipe", "pipe"] })
    let output = Buffer.alloc(0), errors = Buffer.alloc(0)
    const timer = setTimeout(() => {
      child.kill("SIGKILL")
      reject(Error("installed Core helper deadline expired"))
    }, HELPER_MS)
    child.on("error", reject)
    child.stdout.on("data", chunk => { output = Buffer.concat([output, chunk]); if (output.length > MAX_FRAME) child.kill() })
    child.stderr.on("data", chunk => { errors = Buffer.concat([errors, chunk]); if (errors.length > MAX_FRAME) child.kill() })
    child.stdin.on("error", () => {})
    child.on("close", code => {
      clearTimeout(timer)
      if (code !== 0 || output.length > MAX_FRAME || errors.length > MAX_FRAME) {
        const failure = /^git-harness Pi helper unverified: ([a-z_]+)\r?\n(?:git-harness Pi helper diagnostic: ([0-3]),([0-9]{1,2}),([0-9]{1,2}),([0-9]{1,6}),([0-9]{1,2}),([0-9]{1,6})\r?\n)?$/.exec(errors.toString("utf8"))
        const diagnostic = failure?.[2] === undefined ? undefined : helperDiagnostic(failure.slice(2).map(Number))
        if (!failure || !failureCodes.has(failure[1]) || (failure[2] !== undefined && !diagnostic))
          return reject(Error("helper_failed"))
        const refused = Error(failure[1])
        if (diagnostic) Object.assign(refused, { diagnostic })
        return reject(refused)
      }
      try { accept(JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(output))) }
      catch { reject(Error("invalid installed Core helper response")) }
    })
    child.stdin.end(JSON.stringify(value) + "\n")
  })
}

export default function (pi: ExtensionAPI) {
  if (!(process.platform === "linux" || process.platform === "darwin"))
    throw Error("git-harness Pi requires Linux or macOS interfaces")
  let current: Scope | undefined
  const snapshot = (scope: Scope): Native | undefined => {
    try {
      if (!scope.active || current !== scope || realpathSync(scope.ctx.cwd) !== scope.launch ||
          scope.ctx.sessionManager.getSessionId() !== scope.sid ||
          canonicalFile(scope.ctx.sessionManager.getSessionFile() ?? "") !== scope.file) return
      pi.getSessionName() // Native fence plus our explicit retired-instance state.
      const leaf = scope.ctx.sessionManager.getLeafId()
      const mode = scope.ctx.mode
      if (mode !== "tui") return
      if (leaf !== null && (typeof leaf !== "string" || !/^[0-9a-f]{8}$/.test(leaf))) return
      return { client_version: clientVersion, client_entry: clientEntry, client_executable: clientExecutable, explicit_extension: explicitExtension,
        mode, pid: process.pid, session_id: scope.sid,
        launch_directory: scope.launch, agent_directory: realpathSync(resolve(getAgentDir())),
        session_directory: canonicalPath(scope.ctx.sessionManager.getSessionDir()),
        session_file: scope.file, leaf_id: leaf, idle: scope.ctx.isIdle(),
        pending: scope.ctx.hasPendingMessages(), closing: scope.closing }
    } catch { return }
  }
  const close = async (scope: Scope) => {
    scope.active = false
    for (const socket of scope.connections) socket.destroy()
    // A completed old handle must never touch a newly bound listener.
    if (!scope.server.listening) { scope.server.unref(); return }
    try {
      const node = lstatSync(scope.endpoint, { bigint: true })
      if (!node.isSocket() || node.ino !== scope.inode) {
        scope.server.unref(); warn("endpoint changed; automatic cleanup is unknown"); return
      }
    } catch { scope.server.unref(); warn("endpoint unavailable; cleanup is unknown"); return }
    await new Promise<void>(done => scope.server.close(() => done()))
    try { rmdirSync(scope.directory) } catch { warn("own endpoint directory cleanup incomplete") }
  }
  const matchesOrigin = (scope: Scope, native: Native | undefined) => {
    const origin = scope.origin
    return native && origin && ["agent_directory", "session_directory", "session_file", "launch_directory"]
      .every(key => (native as any)[key] === origin[key])
  }
  const selected = (scope: Scope, request: any) => {
    if (!scope.target || typeof request.agent_id !== "string" || !request.agent_id ||
        request.session_id !== scope.sid) return false
    let fd: number | undefined
    try {
      if (realpathSync(scope.target) !== scope.target) return false
      fd = openSync(scope.target, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK)
      const before = fstatSync(fd)
      if (!before.isFile() || before.uid !== process.getuid!() || before.size > 1048576) return false
      const bytes = Buffer.alloc(1048577)
      let size = 0, count = 0
      while ((count = readSync(fd, bytes, size, bytes.length - size, null)) > 0) {
        size += count
        if (size > 1048576) return false
      }
      const after = fstatSync(fd), path = lstatSync(scope.target)
      if (["dev", "ino", "size", "mtimeMs", "ctimeMs"].some(key =>
          (before as any)[key] !== (after as any)[key] || (before as any)[key] !== (path as any)[key])) return false
      const data = JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes.subarray(0, size)))
      return data?.harness === "pi" && data.agent_id === request.agent_id &&
        data.pi?.session_id === scope.sid && data.pi.socket === scope.endpoint
    } catch { return false }
    finally { if (fd !== undefined) closeSync(fd) }
  }
  const respond = (scope: Scope, socket: Socket, request: any) => {
    const base = Object.fromEntries(Object.entries(request).filter(([key]) => key !== "message"))
    let native = snapshot(scope)
    let status = !scope.active ? "revoked" : "unknown"
    const bound = matchesOrigin(scope, native)
    const observation = request.operation === "probe" && request.agent_id === undefined &&
      request.session_id === undefined
    if (native && bound && (observation || selected(scope, request))) {
      if (request.operation === "probe") status = "current"
      else if (!scope.closing) {
        // Read-only observation grants nothing. Recheck the real selection at SEND.
        status = "uncertain"
        try {
          pi.sendUserMessage(request.message, { deliverAs: "followUp" })
          status = "submitted"
        } catch { /* possible submission, no retry */ }
        native = snapshot(scope)
      }
    } else native = undefined
    socket.end(JSON.stringify({ ...base, status, native: native ?? null }) + "\n")
  }
  const listen = (scope: Scope) => new Promise<void>((accept, reject) => {
    scope.server.on("error", reject)
    scope.server.on("connection", socket => {
      if (scope.connections.size >= 4) { socket.destroy(); return }
      scope.connections.add(socket)
      let data = Buffer.alloc(0), used = false
      const timer = setTimeout(() => socket.destroy(), FRAME_MS)
      socket.on("close", () => { clearTimeout(timer); scope.connections.delete(socket) })
      socket.on("error", () => {})
      socket.on("data", chunk => {
        if (used) { socket.destroy(); return }
        data = Buffer.concat([data, chunk])
        if (data.length > MAX_FRAME) { socket.destroy(); return }
        if (!data.includes(10)) return
        used = true
        try {
          if (data.at(-1) !== 10 || data.subarray(0, -1).includes(10)) throw Error("frame")
          const raw = new TextDecoder("utf-8", { fatal: true }).decode(data.subarray(0, -1))
          const request = JSON.parse(raw)
          const observation = request.operation === "probe" && request.agent_id === undefined &&
            request.session_id === undefined
          const keys = observation ? ["version", "operation"] : ["version", "operation", "agent_id", "session_id"]
          if (request.operation === "send") keys.push("message")
          if (JSON.stringify(request) !== raw || JSON.stringify(Object.keys(request)) !== JSON.stringify(keys) ||
              request.version !== 1 || !["probe", "send"].includes(request.operation) ||
              !observation && (typeof request.agent_id !== "string" || !request.agent_id ||
                typeof request.session_id !== "string" || !request.session_id) ||
              request.operation === "send" && (typeof request.message !== "string" || !request.message)) throw Error("request")
          respond(scope, socket, request)
        } catch { socket.destroy() }
      })
    })
    scope.server.listen(scope.endpoint, () => {
      chmodSync(scope.endpoint, 0o600)
      scope.inode = lstatSync(scope.endpoint, { bigint: true }).ino
      accept()
    })
  })
  pi.on("session_start", async (_event, ctx) => {
    if (current?.active) {
      if (snapshot(current)) return // Repeated start of the same exact runtime.
      await close(current)
    }
    const file = ctx.sessionManager.getSessionFile()
    if (!file) { warn("nonpersistent native session is unverified"); return }
    const scope: Scope = { ctx, sid: ctx.sessionManager.getSessionId(), file: canonicalFile(file),
      launch: realpathSync(ctx.cwd), directory: "", endpoint: "",
      server: createServer(), active: true, closing: false, connections: new Set() }
    current = scope
    try {
      const native = snapshot(scope)
      if (!native) throw Error("native startup context changed")
      const prepared = await invoke("prepare", { extension, native }, scope.launch)
      if (prepared.launch_directory !== scope.launch || typeof prepared.target !== "string") throw Error("target resolution mismatch")
      scope.directory = privateDirectory(prepared.directory)
      scope.endpoint = scope.directory + "/native.sock"
      await listen(scope)
      scope.target = prepared.target
      scope.origin = native
      const registration = await invoke("register", { extension, native: snapshot(scope), socket: scope.endpoint, target: prepared.target }, scope.launch)
      if (!scope.active || current !== scope || !snapshot(scope) || registration.target !== prepared.target ||
          registration.session_id !== scope.sid || typeof registration.agent_id !== "string" ||
          !registration.agent_id) throw Error("registration target mismatch")
    } catch (error) {
      const code = error instanceof Error && failureCodes.has(error.message) ? error.message : "startup"
      const diagnostic = error instanceof Error ? helperDiagnostic((error as Error & { diagnostic?: unknown }).diagnostic) : undefined
      warn("startup did not verify Core registration [" + code + "]" + (diagnostic ? " [d:" + diagnostic.join(",") + "]" : ""))
      if (code !== "native_publication" || !scope.target || !matchesOrigin(scope, snapshot(scope))) await close(scope)
    }
  })
  pi.on("session_shutdown", async event => {
    const scope = current
    if (!scope?.active || scope.closing) return
    scope.closing = true
    // This callback owns only these exact socket resources. Worker cleanup is
    // performed by captured managed handles or worker self-exit/manual GC.
    await close(scope)
    if (current === scope) current = undefined
  })
}
