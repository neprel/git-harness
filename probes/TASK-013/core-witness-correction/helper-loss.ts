// Ordinary isolated bridge regression. Synthetic context/helper, no native client.
import { strict as assert } from "node:assert"
import { mkdtempSync, readFileSync, writeFileSync, unlinkSync, rmSync } from "node:fs"
import { tmpdir } from "node:os"
import { resolve } from "node:path"

const directory = mkdtempSync(tmpdir() + "/gh-helper-test-")
const source = resolve(process.argv[2] ?? "src/git_harness/harnesses/opencode/registration.ts")
const original = readFileSync(source, "utf8")
// Replace only Solid's scheduler; retain the complete product helper/socket code.
const shim = 'const createEffect = (fn: () => void) => fn(); const createRoot = (fn: any) => fn(() => {});'
const adapted = original.replace('import { createEffect, createRoot } from "solid-js"', shim)
assert.notEqual(adapted, original)
const modulePath = directory + "/registration.ts"
writeFileSync(modulePath, adapted)
const spawn = Bun.spawn
let activation: any
let enrollment: any
const states: string[] = []
let removeEndpoint = false
let replaceEndpoint = false
Bun.spawn = (() => {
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
  const { registration } = await import(modulePath)
  bridge = registration({ app: { version: "2.0.23" }, location: { directory },
    ui: { router: { current: () => ({ type: "session", sessionID: "A" }) } },
    client: { server: { info: async () => ({ version: "2.0.23", pid: 1234, urls: ["http://127.0.0.1:12345"] }) } },
  }, { target: directory + "/agent.json", launchDirectory: directory, helper: ["synthetic"],
    observe(event: string, value: any) { if (event === "activation") activation = value },
  })
  await bridge.settled()
  await bridge.captureCleanup()()
  assert.deepEqual(states, ["current"])
  removeEndpoint = true
  await assert.rejects(bridge.captureCleanup()(), /unknown; cleanup refused/)
  removeEndpoint = false
  replaceEndpoint = true
  await assert.rejects(bridge.captureCleanup()(), /unknown; cleanup refused/)
  assert.deepEqual(states, ["current", "unknown", "unknown"])
  console.log(JSON.stringify({ current: states[0], missing: states[1], replaced: states[2], callback_refused: true }))
} finally {
  Bun.spawn = spawn
  bridge?.dispose()
  if (activation) rmSync(activation.endpoint.replace(/\/view.sock$/, ""), { recursive: true, force: true })
  rmSync(directory, { recursive: true, force: true })
}
