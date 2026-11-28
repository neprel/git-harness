// Ordinary policy regression: actual product bridge, synthetic SDK cache/helper.
import { strict as assert } from "node:assert"
import { mkdtempSync, readFileSync, writeFileSync, rmSync } from "node:fs"
import { tmpdir } from "node:os"
import { resolve } from "node:path"

const directory = mkdtempSync(tmpdir() + "/gh-family-test-")
const source = readFileSync(resolve(process.argv[2] ?? "src/git_harness/harnesses/opencode/registration.ts"), "utf8")
const shim = 'const effects: Array<() => void> = []; const createEffect = (fn: () => void) => { effects.push(fn); fn() }; const createRoot = (fn: any) => fn(() => {}); export const refresh = () => effects.forEach(fn => fn());'
const adapted = source.replace('import { createEffect, createRoot } from "solid-js"', shim)
assert.notEqual(adapted, source)
writeFileSync(directory + "/registration.ts", adapted)
let route: any = { type: "session", sessionID: "child" }
const metadata = new Map<string, any>([["child", { id: "child", parentID: "A" }], ["A", { id: "A" }]])
const events: Array<{ event: string; value: any }> = []
const helperContexts: any[] = []
const states: string[] = []
const receipts = new Map<string, any>()
const originalSpawn = Bun.spawn
Bun.spawn = (() => {
  let output: ReadableStreamDefaultController<Uint8Array>
  let finish: (code: number) => void
  let phase = 0
  let operation: string
  let enrollment: any
  const exited = new Promise<number>((resolve) => { finish = resolve })
  const emit = (value: any) => output.enqueue(new TextEncoder().encode(JSON.stringify(value) + "\n"))
  const complete = (code: number) => { output.close(); finish(code) }
  return {
    stdout: new ReadableStream<Uint8Array>({ start(controller) { output = controller } }),
    stderr: new ReadableStream({ start(controller) { controller.close() } }),
    exited, kill() {},
    stdin: {
      flush: async () => {}, end() {},
      write(raw: string) {
        const message = JSON.parse(raw)
        if (phase++ === 0) {
          operation = message.operation
          const context = message.context
          helperContexts.push(context)
          if (operation === "cleanup") {
            enrollment = message.enrollment
            emit({ operation: "verify", request: { challenge: "cleanup", enrollment } })
            return
          }
          const key = { target: context.target, launch_directory: context.launch_directory,
            harness: "opencode", session_id: context.session_id, token: context.token,
            process: { pid: process.pid } }
          const responder = { process: { pid: process.pid }, identity: JSON.stringify({
            version: 2, origin: { version: 1, mode: "managed", service_file: "/fixture/service.json", database: "/fixture/opencode.db" }, setup: context.setup, endpoint: context.endpoint,
            backend: { pid: 1234, created_at: 1 }, url: "http://127.0.0.1:12345" }) }
          enrollment = receipts.get(context.token) ?? { transaction_id: "test",
            owner: { key, agent_id: "label-" + context.token, runtime_id: "runtime-" + context.token }, responder }
          receipts.set(context.token, enrollment)
          emit({ operation: "authorize", request: { challenge: "authorize", invocation: { key, responder } } })
        } else if (operation === "cleanup") {
          states.push(message.state)
          if (message.state === "unknown") {
            emit({ operation: "error", reason: "unknown; cleanup refused" }); complete(1)
          } else { emit({ operation: "result", removed: [] }); complete(0) }
        } else if (phase === 2) {
          assert.equal(message.verified, true)
          emit({ operation: "enroll", request: { challenge: "enroll", enrollment } })
        } else {
          assert.equal(message.state, "current")
          emit({ operation: "result", receipt: { enrollment, descriptor: { agent_id: enrollment.owner.agent_id } } })
          complete(0)
        }
      },
    },
  }
}) as typeof Bun.spawn
let bridge: any
async function witness(enrollment: any) {
  const challenge = "family-" + Date.now() + Math.random()
  return new Promise<string>((resolve, reject) => {
    let bytes = ""
    const timer = setTimeout(() => reject(Error("witness timeout")), 1000)
    Bun.connect({ unix: JSON.parse(enrollment.responder.identity).endpoint,
      socket: {
        open(socket) { socket.write(JSON.stringify({ operation: "verify", challenge, enrollment }) + "\n") },
        data(socket, data) {
          bytes += data.toString()
          if (!bytes.includes("\n")) return
          try {
            const reply = JSON.parse(bytes)
            assert.equal(reply.challenge, challenge)
            assert.deepEqual(reply.enrollment, enrollment)
            resolve(reply.state)
          } catch (error) { reject(error) }
          clearTimeout(timer); socket.end()
        },
        error(socket, error) { clearTimeout(timer); reject(error) },
      },
    }).catch((error) => { clearTimeout(timer); reject(error) })
  })
}
try {
  const { registration, refresh } = await import(directory + "/registration.ts")
  bridge = registration({ app: { version: "2.0.23" }, location: { directory },
    data: { session: { get: (sid: string) => metadata.get(sid) } },
    ui: { router: { current: () => route } },
    client: { server: { info: async () => ({ version: "2.0.23", pid: 1234, urls: ["http://127.0.0.1:12345"] }) } },
  }, { target: directory + "/agent.json", launchDirectory: directory, helper: ["synthetic"],
    observe(event: string, value: any) { events.push({ event, value }) },
  })
  await bridge.settled()
  const first = events.find((item) => item.event === "init")!.value
  assert.equal(first.activation.session_id, "A") // Initially viewed child never owns registration.
  const token = first.activation.token
  const initialHelpers = helperContexts.length
  route = { type: "session", sessionID: "A" }; refresh(); await bridge.settled()
  route = { type: "session", sessionID: "child" }; refresh(); await bridge.settled()
  metadata.set("background", { id: "background", parentID: "A" }); refresh(); await bridge.settled()
  assert.equal(helperContexts.length, initialHelpers)
  assert.equal(events.filter((item) => item.event === "activation").length, 1)
  assert.equal(events.filter((item) => item.event === "retired").length, 0)
  assert.equal(await witness(first.receipt.enrollment), "current")
  assert.deepEqual(await bridge.repeat(), first.receipt)
  assert.equal(helperContexts.at(-1).session_id, "A")
  for (const [sid, records] of [
    ["unknown", []],
    ["orphan", [["orphan", { id: "orphan", parentID: "absent" }]]],
    ["cycle", [["cycle", { id: "cycle", parentID: "cycle" }]]],
    ["wrong", [["wrong", { id: "another" }]]],
  ] as Array<[string, Array<[string, any]>]>) {
    for (const [id, info] of records) metadata.set(id, info)
    assert.equal(await witness(first.receipt.enrollment), "current") // SEND pre-admission sample.
    route = { type: "session", sessionID: sid }; refresh(); await bridge.settled()
    assert.equal(await witness(first.receipt.enrollment), "unknown")
    await assert.rejects(first.cleanup(), /unknown; cleanup refused/)
    assert.equal(events.filter((item) => item.event === "retired").length, 0)
    route = { type: "session", sessionID: "child" }; refresh(); await bridge.settled()
    assert.equal(await witness(first.receipt.enrollment), "unknown") // Post-admission cannot erase X.
    await assert.rejects(first.cleanup(), /unknown; cleanup refused/)
    metadata.set(sid, { id: sid, parentID: "A" }); refresh(); await bridge.settled()
    assert.equal(await witness(first.receipt.enrollment), "current")
    assert.deepEqual(await bridge.repeat(), first.receipt)
  }
  for (const sid of ["pendingX", "pendingY"]) {
    route = { type: "session", sessionID: sid }; refresh(); await bridge.settled()
  }
  route = { type: "session", sessionID: "A" }; refresh(); await bridge.settled()
  metadata.set("pendingX", { id: "pendingX", parentID: "A" }); refresh(); await bridge.settled()
  assert.equal(await witness(first.receipt.enrollment), "unknown")
  metadata.set("pendingY", { id: "pendingY", parentID: "A" }); refresh(); await bridge.settled()
  assert.equal(await witness(first.receipt.enrollment), "current")
  assert.deepEqual(await bridge.repeat(), first.receipt)
  route = { type: "session", sessionID: "hiddenB" }; refresh(); await bridge.settled()
  route = { type: "session", sessionID: "A" }; refresh(); await bridge.settled()
  assert.equal(await witness(first.receipt.enrollment), "unknown")
  metadata.set("B", { id: "B" })
  metadata.set("hiddenB", { id: "hiddenB", parentID: "B" }); refresh(); await bridge.settled()
  assert.equal(await witness(first.receipt.enrollment), "revoked")
  const recovered = events.filter((item) => item.event === "init").at(-1)!.value
  assert.equal(recovered.activation.session_id, "A")
  assert.notEqual(recovered.activation.token, token)
  assert.equal(await witness(recovered.receipt.enrollment), "current")
  route = { type: "session", sessionID: "B" }; refresh(); await bridge.settled()
  const second = events.filter((item) => item.event === "init").at(-1)!.value
  assert.equal(second.activation.session_id, "B")
  assert.notEqual(second.activation.token, token)
  assert.equal(states.at(-1), "revoked")
  assert.equal(await witness(first.receipt.enrollment), "revoked")
  route = { type: "session", sessionID: "A" }; refresh(); await bridge.settled()
  const reentry = events.filter((item) => item.event === "init").at(-1)!.value
  assert.equal(reentry.activation.session_id, "A")
  assert.notEqual(reentry.activation.token, token)
  assert(!helperContexts.some((context) => ["child", "background", "orphan", "cycle", "unknown", "wrong"].includes(context.session_id)))
  console.log(JSON.stringify({ initial_child_registers_root: true, family_keeps_token: true,
    background_no_registration: true, incomplete_unknown: true, cycle_unknown: true, unknown_roundtrip_stays_unknown: true,
    resolved_same_family_preserves_token: true, resolved_unrelated_retires_token: true, multiple_pending_retained: true,
    unrelated_root_retires: true, reentry_fresh_token: true }))
} finally {
  Bun.spawn = originalSpawn
  bridge?.dispose()
  rmSync(directory, { recursive: true, force: true })
}
