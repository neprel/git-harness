// git-harness:managed-pi:v1
import { type ExtensionAPI, type ExtensionContext, getAgentDir, VERSION } from "@earendil-works/pi-coding-agent"
import { createServer, type Server, type Socket } from "node:net"
import { spawn } from "node:child_process"
import { chmodSync, lstatSync, mkdtempSync, realpathSync, rmdirSync } from "node:fs"
import { dirname, join, resolve } from "node:path"
import { fileURLToPath } from "node:url"
import { TextDecoder } from "node:util"

const helper: readonly string[] = ["/workspace/works/.venv/bin/python", "-I", "-B", "-c", "# git-harness:managed-command:v1\nimport hashlib,json,sys\nfrom pathlib import Path\nfrom importlib import metadata,util\ntry:\n    version,origin,expected=sys.argv[1:4]\n    spec=util.find_spec(\"git_harness\")\n    if metadata.version(\"git-harness\") != version or spec is None or spec.origin is None:\n        raise ValueError()\n    actual=Path(spec.origin).resolve()\n    if str(actual) != origin:\n        raise ValueError()\n    files=sorted(p for p in actual.parent.rglob(\"*\") if p.is_file() and p.suffix in {\".py\",\".ts\"})\n    records=[(str(p.relative_to(actual.parent)),hashlib.sha256(p.read_bytes()).hexdigest())\n             for p in files]\n    digest=hashlib.sha256(json.dumps(records,separators=(\",\",\":\")).encode()).hexdigest()\n    if digest != expected:\n        raise ValueError()\nexcept (ValueError,TypeError,OSError,ImportError,AttributeError):\n    print(\"installation_changed: configured git-harness is missing or changed; \"\n          \"reinstall the pinned version and rerun config\",file=sys.stderr)\n    raise SystemExit(4)\nfrom git_harness.harnesses.pi.registration import main\nraise SystemExit(main(sys.argv[4:]))\n", "1.0.0", "/workspace/works/.venv/lib/python3.12/site-packages/git_harness/__init__.py", "7dcb12ac43cde0b3672d7d7c157c2c87a63dc41be3a6ebe8c44df8a43ada6015"]
const MAX_FRAME = 65536
const FRAME_MS = 2000
const HELPER_MS = 5000
const failureCodes = new Set(["native_context", "native_mode", "native_parent", "native_command",
  "native_route", "native_resource", "native_changed", "native_build", "native_operation", "helper_failed"])
const extension = realpathSync(fileURLToPath(import.meta.url))
const clientEntry = realpathSync(process.argv[1])
// Retain only this resource selection, never full argv or possible API keys.
const explicitExtension = process.argv.some((arg, index) => {
  if (arg !== "-e" && arg !== "--extension") return false
  try { return realpathSync(resolve(process.argv[index + 1])) === extension }
  catch { return false }
})

type Owner = { agent_id: string; process: { pid: number; created_at: number }; runtime_id: string }
type Native = {
  client_entry: string; explicit_extension: boolean; mode: "tui";
  client_version: string; pid: number; session_id: string; launch_directory: string;
  agent_directory: string; session_directory: string; session_file: string;
  leaf_id: string | null; idle: boolean; pending: boolean; closing: boolean
}
type Scope = {
  ctx: ExtensionContext; sid: string; file: string; launch: string;
  directory: string; endpoint: string; server: Server; inode?: bigint;
  active: boolean; closing: boolean; owner?: Owner; receipt?: any;
  connections: Set<Socket>
}

function frozen<T>(value: T): T {
  if (value && typeof value === "object" && !Object.isFrozen(value)) {
    for (const child of Object.values(value)) frozen(child)
    Object.freeze(value)
  }
  return value
}
const same = (left: unknown, right: unknown) => JSON.stringify(left) === JSON.stringify(right)
const canonicalFile = (value: string) => join(realpathSync(dirname(value)), resolve(value).split("/").at(-1)!)
const warn = (reason: string) => console.error("git-harness Pi: " + reason)

function invoke(mode: "prepare" | "register" | "finalize", value: any, cwd: string): Promise<any> {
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
        const failure = /^git-harness Pi helper unverified: ([a-z_]+)\r?\n$/.exec(errors.toString("utf8"))
        return reject(Error(failure && failureCodes.has(failure[1]) ? failure[1] : "helper_failed"))
      }
      try { accept(JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(output))) }
      catch { reject(Error("invalid installed Core helper response")) }
    })
    child.stdin.end(JSON.stringify(value) + "\n")
  })
}

export default function (pi: ExtensionAPI) {
  if (process.platform !== "linux" || process.arch !== "arm64" || VERSION !== "0.80.6")
    throw Error("git-harness Pi requires the verified Linux ARM 0.80.6 build")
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
      return { client_version: VERSION, client_entry: clientEntry, explicit_extension: explicitExtension,
        mode, pid: process.pid, session_id: scope.sid,
        launch_directory: scope.launch, agent_directory: realpathSync(resolve(getAgentDir())),
        session_directory: realpathSync(scope.ctx.sessionManager.getSessionDir()),
        session_file: scope.file, leaf_id: leaf, idle: scope.ctx.isIdle(),
        pending: scope.ctx.hasPendingMessages(), closing: scope.closing }
    } catch { return }
  }
  const close = async (scope: Scope) => {
    scope.active = false
    for (const socket of scope.connections) socket.destroy()
    try {
      const node = lstatSync(scope.endpoint, { bigint: true })
      if (!node.isSocket() || node.ino !== scope.inode) {
        scope.server.unref(); warn("endpoint changed; automatic cleanup is unknown"); return
      }
    } catch { scope.server.unref(); warn("endpoint unavailable; cleanup is unknown"); return }
    await new Promise<void>(done => scope.server.close(() => done()))
    try { rmdirSync(scope.directory) } catch { warn("own endpoint directory cleanup incomplete") }
  }
  const respond = (scope: Scope, socket: Socket, request: any) => {
    const base = Object.fromEntries(Object.entries(request).filter(([key]) => key !== "message"))
    let native = snapshot(scope)
    let status = !scope.active ? "revoked" : "unknown"
    const origin = scope.receipt?.context
    const bound = native && origin && ["agent_directory", "session_directory", "session_file", "launch_directory"]
      .every(key => (native as any)[key] === origin[key])
    if (scope.owner && same(request.owner, scope.owner) && request.session_id === scope.sid && native && bound) {
      if (request.operation === "probe") status = "current"
      else if (!scope.closing) {
        // The public API discards its asynchronous Promise. Never invent acceptance.
        status = "uncertain"
        try { pi.sendUserMessage(request.message, { deliverAs: "followUp" }) } catch { /* uncertain, no retry */ }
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
          const keys = ["version", "operation", "challenge", "owner", "session_id"]
          if (request.operation === "send") keys.push("message")
          if (JSON.stringify(request) !== raw || !same(Object.keys(request), keys) ||
              request.version !== 1 || !["probe", "send"].includes(request.operation) ||
              typeof request.challenge !== "string" || !/^[0-9a-f]{32}$/.test(request.challenge) ||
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
    const directory = mkdtempSync("/tmp/gh-pi-"); chmodSync(directory, 0o700)
    const scope: Scope = { ctx, sid: ctx.sessionManager.getSessionId(), file: canonicalFile(file),
      launch: realpathSync(ctx.cwd), directory, endpoint: directory + "/native.sock",
      server: createServer(), active: true, closing: false, connections: new Set() }
    current = scope
    try {
      await listen(scope)
      const native = snapshot(scope)
      if (!native) throw Error("native startup context changed")
      const prepared = await invoke("prepare", { extension, native }, scope.launch)
      if (prepared.launch_directory !== scope.launch || typeof prepared.target !== "string") throw Error("target resolution mismatch")
      const receipt = await invoke("register", { extension, native: snapshot(scope), socket: scope.endpoint, target: prepared.target }, scope.launch)
      if (!scope.active || current !== scope || !snapshot(scope) || receipt.target !== prepared.target ||
          receipt.session_id !== scope.sid || !receipt.owner?.agent_id ||
          receipt.owner.process?.pid !== process.pid || receipt.owner.runtime_id !== "pi:" + scope.sid) throw Error("registration receipt mismatch")
      scope.receipt = frozen(receipt)
      scope.owner = scope.receipt.owner
    } catch (error) {
      const code = error instanceof Error && failureCodes.has(error.message) ? error.message : "startup"
      warn("startup did not verify Core registration [" + code + "]"); await close(scope)
    }
  })
  pi.on("session_shutdown", async event => {
    const scope = current
    if (!scope?.active || scope.closing) return
    scope.closing = true
    const captured = scope.receipt
    try {
      if (event.reason !== "reload" && captured)
        await invoke("finalize", { extension, receipt: captured, native: snapshot(scope) }, scope.launch)
    } catch { warn("original receipt cleanup incomplete") }
    finally { await close(scope); if (current === scope) current = undefined }
  })
}
