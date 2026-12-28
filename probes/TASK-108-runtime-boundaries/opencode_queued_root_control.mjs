// Run explicitly from works/: node ../probes/TASK-108-runtime-boundaries/opencode_queued_root_control.mjs
// Explicit source-body control; Solid reactivity/Bun transport/Native SDK are controlled.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import vm from 'node:vm';
import { stripTypeScriptTypes } from 'node:module';
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'gh-oc-queue-control-'));
const source = fs.readFileSync(process.argv[2] ?? 'src/git_harness/harnesses/opencode/registration.ts', 'utf8');
const plugin = fs.readFileSync('src/git_harness/harnesses/opencode/plugin.ts', 'utf8');
assert(plugin.includes('console.error("git-harness registration refused: " + value.reason)'));
const body = stripTypeScriptTypes(source.replace(/^import .*\n/gm, '')
  .replace('export function registration', 'function registration'));
const result = [];
try {
  for (const change of ['stable', 'queued-root', 'queued-aba', 'helper-refusal', 'unknown-active',
    'foreign-active', 'disposed', 'backend-invalid', 'invalid-json', 'foreign-descriptor']) {
    let effect, selected = 'ses_first', spawned = 0, unknown = false;
    const events = [], consoleRows = [];
    const sandbox = {
      ...Object.fromEntries(['realpathSync', 'mkdtempSync', 'chmodSync', 'lstatSync',
        'unlinkSync', 'rmdirSync'].map(name => [name, fs[name]])),
      Buffer, TextDecoder, Response, process, setTimeout, clearTimeout,
      createRoot(fn) { return fn(() => {}); },
      createEffect(fn) { effect = fn; fn(); },
      Bun: {
        listen(options) { fs.writeFileSync(options.unix, 'CONTROLLED_TRANSPORT'); return { stop() {} }; },
        spawn() {
          spawned++;
          let publish;
          const stdout = new ReadableStream({ start(controller) { publish = controller; } });
          return {
            stdin: {
              write(line) {
                const input = JSON.parse(line);
                const reply = change === 'helper-refusal'
                  ? { operation: 'error', reason: 'CONTROLLED_HELPER_REFUSAL' }
                  : { operation: 'result', descriptor: { harness: 'opencode', agent_id: 'owned',
                      opencode: { session_id: input.context.session_id } } };
                if (change === 'foreign-descriptor') reply.descriptor.opencode.session_id = 'ses_foreign';
                publish.enqueue(new TextEncoder().encode(change === 'invalid-json' ? 'NOT_JSON' : JSON.stringify(reply)));
                publish.close();
              },
              async flush() {}, end() {},
            },
            stdout, stderr: new ReadableStream({ start(controller) { controller.close(); } }),
            exited: Promise.resolve(change === 'helper-refusal' ? 1 : 0), kill() {},
          };
        },
      },
    };
    const registration = vm.runInNewContext(body + '\nregistration', sandbox);
    const context = { location: { directory: root },
      data: { session: { get(id) { return unknown ? undefined : { id }; } } },
      ui: { router: { current() { return { type: 'session', sessionID: selected }; } } },
      client: { server: { async info() { return { pid: change === 'backend-invalid' ? 0 : process.pid, urls: ['http://127.0.0.1'] }; } } },
    };
    const current = registration(context, { target: path.join(root, 'target.json'),
      launchDirectory: root, helper: ['CONTROLLED_HELPER'],
      observe(event, value) {
        events.push({ event, value });
        if (event === 'refused') consoleRows.push('git-harness registration refused: ' + value.reason);
      },
    });
    if (change === 'queued-root' || change === 'queued-aba') { selected = 'ses_second'; effect(); }
    if (change === 'queued-aba') { selected = 'ses_first'; effect(); }
    if (change === 'unknown-active') unknown = true;
    if (change === 'foreign-active') selected = 'ses_foreign';
    if (change === 'disposed') current.dispose();
    await current.settled();
    current.dispose();
    if (['stable', 'queued-root', 'queued-aba'].includes(change)) {
      assert.deepEqual(events.map(row => row.event), ['init']);
      assert.equal(events[0].value.descriptor.opencode.session_id, selected);
      assert.equal(consoleRows.length, 0);
    } else {
      assert.deepEqual(events.map(row => row.event), ['refused']);
      assert.equal(consoleRows.length, 1);
      if (change === 'helper-refusal')
        assert.equal(events[0].value.reason, 'Error: CONTROLLED_HELPER_REFUSAL');
      if (['unknown-active', 'foreign-active'].includes(change))
        assert.equal(events[0].value.reason, 'Error: OpenCode root changed before init');
      if (change === 'disposed')
        assert.equal(events[0].value.reason, 'Error: OpenCode registration disposed');
    }
    assert.equal(spawned, ['unknown-active', 'foreign-active', 'disposed', 'backend-invalid'].includes(change) ? 0 : 1);
    result.push({ change, spawned, refused: consoleRows.length,
      initialized: events.filter(row => row.event === 'init').length });
  }
  console.log(JSON.stringify({ controlled_solid_bun_sdk: true, result }));
} finally { fs.rmSync(root, { recursive: true, force: true }); }
