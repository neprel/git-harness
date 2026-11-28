// Ordinary isolated bridge regression. Synthetic context/helper, no native client.
import { strict as assert } from "node:assert"
import { mkdtempSync, readFileSync, writeFileSync, unlinkSync, rmSync } from "node:fs"
import { tmpdir } from "node:os"
import { resolve } from "node:path"

const directory = mkdtempSync(tmpdir() + "/gh-helper-test-")
const source = resolve(process.argv[2] ?? "src/git_harness/harnesses/opencode/registration.ts")
const original = readFileSync(source, "utf8")
// Replace only Solid's scheduler; retain the complete product helper/socket code.
const shim = 'const effects: Array<() => void> = []; const createEffect = (fn: () => void) => { effects.push(fn); fn() }; const createRoot = (fn: any) => fn(() => {}); export const refresh = () => effects.forEach(fn => fn());'
const adapted = original.replace('import { createEffect, createRoot } from "solid-js"', shim)
assert.notEqual(adapted, original)
const modulePath = directory + "/registration.ts"
writeFileSync(modulePath, adapted)
const spawn = Bun.spawn
let captured: any
let route: any = { type: "session", sessionID: "A" }
const environments: any[] = []
const originalFile = process.env.GIT_HARNESS_FILE
process.env.GIT_HARNESS_FILE = "startup-record"
let activation: any
let enrollment: any
const states: string[] = []
let removeEndpoint = false
let replaceEndpoint = false
Bun.spawn = ((argv: any, options: any) => {
  environments.push(options.env?.GIT_HARNESS_FILE)
  let output: ReadableStreamDefaultController<Uint8Array>
  let finish: (value: number) => void
  let operation: string
  let phase = 0
  const exited = new Promise<number>((resolve) => { finish = resolve })
  const emit = (value: any) => output.enqueue(new TextEncoder().encode(JSON.stringify(value) + "\n"))
  const complete = (code: number) => { output.close(); finish(code) }
  const child = {
    stdout: new ReadableStream<Uint8Array>({ start(controller) { output = controller } }),
    stderr: new ReadableStream({ start(controller) { controller.close() } }),
    exited, kill() {},
    stdin: {
      flush: async () => {}, end() {},
      write(raw: string) {
        const message = JSON.parse(raw)
        if (phase++ === 0) {
          operation = message.operation
          if (operation === "cleanup") {
            if (removeEndpoint) unlinkSync(activation.endpoint)
            if (replaceEndpoint) writeFileSync(activation.endpoint, "replacement")
            emit({ operation: "verify", request: { challenge: "cleanup", enrollment } })
            return
          }
          const key = { target: activation.target, launch_directory: activation.launch_directory,
            harness: "opencode", session_id: activation.session_id, token: activation.token,
            process: { pid: process.pid } }
          const responder = { process: { pid: process.pid }, identity: JSON.stringify({
            version: 1, setup: activation.setup, endpoint: activation.endpoint,
            backend: { pid: 1234, created_at: 1 }, url: "http://127.0.0.1:12345" }) }
          enrollment = { transaction_id: "test", owner: { key, agent_id: "label", runtime_id: "runtime" }, responder }
          emit({ operation: "authorize", request: { challenge: "authorize", invocation: { key, responder } } })
        } else if (operation === "cleanup") {
          states.push(message.state)
          if (message.state === "unknown") {
            emit({ operation: "error", reason: "native owner unknown; cleanup refused" })
            complete(1)
          } else {
            emit({ operation: "result", removed: [] }); complete(0)
          }
        } else if (phase === 2) {
          assert.equal(message.verified, true)
          emit({ operation: "enroll", request: { challenge: "enroll", enrollment } })
        } else {
          assert.equal(message.state, "current")
          emit({ operation: "result", receipt: { enrollment, descriptor: { agent_id: "label" } } })
          complete(0)
        }
      },
    },
  }
  return child
}) as typeof Bun.spawn
let bridge: any
try {
  const { registration, refresh } = await import(modulePath)
  bridge = registration({ app: { version: "2.0.23" }, location: { directory },
    data: { session: { get: (sid: string) => ({ id: sid }) } },
    ui: { router: { current: () => route } },
    client: { server: { info: async () => ({ version: "2.0.23", pid: 1234, urls: ["http://127.0.0.1:12345"] }) } },
  }, { target: directory + "/agent.json", launchDirectory: directory, helper: ["synthetic"],
    observe(event: string, value: any) { if (event === "activation") activation = value; if (event === "init") captured = value.cleanup },
  })
  await bridge.settled()
  assert.equal(typeof captured, "function")
  await captured()
  assert.deepEqual(states, ["current"])
  process.env.GIT_HARNESS_FILE = "changed-after-startup"
  route = { type: "home" }; refresh()
  await assert.rejects(bridge.captureCleanup()(), /no enrolled activation/)
  await bridge.settled()
  assert.deepEqual(states, ["current", "revoked"])
  await captured()
  assert.deepEqual(states, ["current", "revoked", "revoked"])
  removeEndpoint = true
  await assert.rejects(captured(), /unknown; cleanup refused/)
  removeEndpoint = false
  replaceEndpoint = true
  await assert.rejects(captured(), /unknown; cleanup refused/)
  assert.deepEqual(states, ["current", "revoked", "revoked", "unknown", "unknown"])
  assert.deepEqual(environments, ["startup-record", "startup-record", "startup-record", "startup-record", "startup-record", "startup-record"])
  console.log(JSON.stringify({ current: states[0], retired_auto: states[1], retired_callback: states[2], missing: states[3], replaced: states[4], environment_frozen: true, callback_refused_after_loss: true }))
} finally {
  Bun.spawn = spawn
  if (originalFile === undefined) delete process.env.GIT_HARNESS_FILE; else process.env.GIT_HARNESS_FILE = originalFile
  bridge?.dispose()
  if (activation) rmSync(activation.endpoint.replace(/\/view.sock$/, ""), { recursive: true, force: true })
  rmSync(directory, { recursive: true, force: true })
}
