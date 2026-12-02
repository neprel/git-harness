// Source/fakes only: no Pi CLI, real SDK, Core registry or model provider.
import assert from 'node:assert/strict'
import { mkdirSync, readFileSync, statSync, existsSync, writeFileSync } from 'node:fs'
import { createConnection } from 'node:net'
const fakeSecret = 'DO_NOT_CAPTURE_SOURCE_FAKE'
process.argv.push('--api-key', fakeSecret)
const originalEntry = process.argv[1]
process.title = 'pi'
assert.equal(process.argv[1], originalEntry)
assert.deepEqual(readFileSync('/proc/self/cmdline', 'utf8').split('\0').filter(Boolean), ['pi'])
const { default: factory } = await import('./extension-candidate.mts')

const sid = '10000000-0000-4000-8000-000000000000'
mkdirSync('/tmp/fake-project', { recursive: true })
mkdirSync('/tmp/fake-profile/sessions/known', { recursive: true })
let idle = true, pending = false, sessionDirectory = '/tmp/fake-profile/sessions/known'
const context = { cwd: '/tmp/fake-project',
  mode: "tui", isIdle: () => idle, hasPendingMessages: () => pending,
  sessionManager: { getSessionId: () => sid,
    getSessionFile: () => '/tmp/fake-profile/sessions/known/native.jsonl',
    getSessionDir: () => sessionDirectory, getLeafId: () => '1234abcd' } }
function fake() {
  const callbacks = {}, messages = []
  const pi = { on: (name, handler) => { callbacks[name] = handler },
    getSessionName: () => 'old getter deliberately remains callable after reload',
    sendUserMessage: (text, options) => { messages.push({ text, options }); return undefined } }
  factory(pi)
  return { callbacks, messages }
}
function exchange(endpoint, request, raw) {
  return new Promise((accept, reject) => {
    const socket = createConnection(endpoint)
    let output = Buffer.alloc(0)
    const timer = setTimeout(() => { socket.destroy(); reject(Error('fake test deadline')) }, 3000)
    socket.on('connect', () => socket.write(raw ?? JSON.stringify(request) + '\n'))
    socket.on('data', chunk => { output = Buffer.concat([output, chunk]) })
    socket.on('error', reject)
    socket.on('close', () => { clearTimeout(timer); accept(output.length ? JSON.parse(output) : null) })
  })
}
const first = fake()
await first.callbacks.session_start({ reason: 'startup' }, context)
let endpoint = readFileSync('/tmp/fake-endpoint', 'utf8')
const originalEndpoint = endpoint
const receipt = JSON.parse(readFileSync('/tmp/fake-receipt.json'))
assert.equal(receipt.context.mode, 'tui')
assert.equal(typeof receipt.context.client_entry, 'string')
assert.equal(receipt.context.explicit_extension, false)
assert.equal(JSON.stringify(receipt).includes(fakeSecret), false)
assert.equal('argv' in receipt.context, false)
assert.equal(statSync(endpoint).mode & 0o777, 0o600)
assert.equal(statSync(endpoint.slice(0, endpoint.lastIndexOf('/'))).mode & 0o777, 0o700)
const request = { version: 1, operation: 'probe', challenge: '1'.repeat(32),
                  owner: receipt.owner, session_id: sid }
const probe = await exchange(endpoint, request)
assert.equal(probe.status, 'current')
assert.equal(probe.native.leaf_id, '1234abcd')
assert.equal(probe.native.idle, true)
assert.equal(existsSync(probe.native.session_file), false)
assert.equal((await exchange(endpoint, { ...request, owner: { ...receipt.owner, agent_id: 'wrong' } })).status, 'unknown')
assert.equal(first.messages.length, 0)
const text = '/literal-no-expansion\nUnicode: Привет 🦉'
const sent = await exchange(endpoint, { ...request, operation: 'send', message: text })
assert.equal(sent.status, 'uncertain')
assert.deepEqual(first.messages, [{ text, options: { deliverAs: 'followUp' } }])
idle = false; pending = true
const busy = await exchange(endpoint, { ...request, operation: 'send', message: 'busy follow-up' })
assert.equal(busy.status, 'uncertain')
assert.equal(busy.native.idle, false)
assert.equal(first.messages.length, 2)
mkdirSync('/tmp/changed-session-directory')
sessionDirectory = '/tmp/changed-session-directory'
assert.equal((await exchange(endpoint, { ...request, operation: 'send', message: 'wrong origin' })).status, 'unknown')
assert.equal(first.messages.length, 2)
sessionDirectory = '/tmp/fake-profile/sessions/known'
assert.equal(await exchange(endpoint, null, '{"version":1,"version":1}\n'), null)
assert.equal(await exchange(endpoint, null, JSON.stringify(request) + '\n' + JSON.stringify(request) + '\n'), null)
assert.equal(await exchange(endpoint, null, 'x'.repeat(65537)), null)
await first.callbacks.session_shutdown({ reason: 'reload' }, context)
assert.equal(existsSync(originalEndpoint), false)
assert.equal(existsSync(originalEndpoint.slice(0, originalEndpoint.lastIndexOf('/'))), false)
assert.equal(readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8').includes('"mode": "finalize"'), false)
const second = fake()
await second.callbacks.session_start({ reason: 'reload' }, context)
endpoint = readFileSync('/tmp/fake-endpoint', 'utf8')
assert.notEqual(endpoint, originalEndpoint)
assert.deepEqual(JSON.parse(readFileSync('/tmp/fake-receipt.json')).owner, receipt.owner)
await second.callbacks.session_shutdown({ reason: 'quit' }, context)
assert.equal(existsSync(endpoint), false)
let modes = readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8').trim().split('\n').map(line => JSON.parse(line).mode)
assert.deepEqual(modes, ['prepare', 'register', 'prepare', 'register', 'finalize'])
assert.equal(second.messages.length, 0)
process.env.GH_PI_FAKE_TIMEOUT = 'register'
const timed = fake()
const started = Date.now()
await timed.callbacks.session_start({ reason: 'startup' }, context)
const elapsed = Date.now() - started
assert.ok(elapsed >= 4900 && elapsed < 7500)
delete process.env.GH_PI_FAKE_TIMEOUT
const last = readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8').trim().split('\n').map(line => JSON.parse(line)).at(-1)
assert.equal(last.mode, 'register')
assert.equal(existsSync(last.value.socket), false)
await timed.callbacks.session_shutdown({ reason: 'quit' }, context)
modes = readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8').trim().split('\n').map(line => JSON.parse(line).mode)
assert.deepEqual(modes, ['prepare', 'register', 'prepare', 'register', 'finalize', 'prepare', 'register'])
const warnings = [], priorConsoleError = console.error
console.error = message => warnings.push(String(message))
try {
  const beforeRPC = readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8')
  context.mode = 'rpc'
  const rpc = fake()
  await rpc.callbacks.session_start({ reason: 'startup' }, context)
  assert.equal(readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8'), beforeRPC)
  context.mode = 'tui'
  for (const code of ['native_command', 'secret-api-key']) {
    process.env.GH_PI_FAKE_REJECT = code
    const rejected = fake()
    await rejected.callbacks.session_start({ reason: 'startup' }, context)
  }
} finally {
  delete process.env.GH_PI_FAKE_REJECT
  context.mode = 'tui'
  console.error = priorConsoleError
}
assert.ok(warnings.some(value => value.endsWith('[native_command]')))
assert.ok(warnings.some(value => value.endsWith('[helper_failed]')))
assert.equal(warnings.join(' ').includes('secret-api-key'), false)
assert.equal(warnings.join(' ').includes(fakeSecret), false)
modes = readFileSync('/tmp/fake-helper-calls.jsonl', 'utf8').trim().split('\n').map(line => JSON.parse(line).mode)
writeFileSync('/tmp/fake-result.json', JSON.stringify({ source_fakes: 'pass', sdk: 'synthetic', core: 'synthetic', pi_launches: 0, model_calls: 0,
  sends: first.messages.length, modes, helper_timeout_ms: elapsed, native_claim: false }, null, 2) + '\n')
console.log('extension source/fakes passed; no Pi, real SDK, Core or model execution')
