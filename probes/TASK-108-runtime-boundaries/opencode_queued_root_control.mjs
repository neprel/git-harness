// Run explicitly from works/: node ../probes/TASK-108-runtime-boundaries/opencode_queued_root_control.mjs
// Explicit source-body control; Solid reactivity/Bun transport/Native SDK are controlled.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import vm from 'node:vm';
import { stripTypeScriptTypes } from 'node:module';
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'gh-oc-queue-control-'));
const source = fs.readFileSync('src/git_harness/harnesses/opencode/registration.ts', 'utf8');
const plugin = fs.readFileSync('src/git_harness/harnesses/opencode/plugin.ts', 'utf8');
assert(plugin.includes('console.error("git-harness registration refused: " + value.reason)'));
const body = stripTypeScriptTypes(source.replace(/^import .*\n/gm, '')
  .replace('export function registration', 'function registration'));
const result = [];
try {
  for (const change of ['stable', 'queued-root', 'helper-refusal']) {
    let effect, selected = 'ses_first', spawned = 0;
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
                publish.enqueue(new TextEncoder().encode(JSON.stringify(reply)));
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
      data: { session: { get(id) { return { id }; } } },
      ui: { router: { current() { return { type: 'session', sessionID: selected }; } } },
      client: { server: { async info() { return { pid: process.pid, urls: ['http://127.0.0.1'] }; } } },
    };
    const current = registration(context, { target: path.join(root, 'target.json'),
      launchDirectory: root, helper: ['CONTROLLED_HELPER'],
      observe(event, value) {
        events.push({ event, value });
        if (event === 'refused') consoleRows.push('git-harness registration refused: ' + value.reason);
      },
    });
    if (change === 'queued-root') { selected = 'ses_second'; effect(); }
    await current.settled();
    current.dispose();
    if (change === 'stable') {
      assert.deepEqual(events.map(row => row.event), ['init']); assert.equal(consoleRows.length, 0);
    } else if (change === 'queued-root') {
      assert.deepEqual(events.map(row => row.event), ['refused', 'init']);
      assert.equal(events[0].value.reason, 'Error: OpenCode root changed before init');
      assert.equal(events[1].value.descriptor.opencode.session_id, 'ses_second');
      assert.equal(consoleRows.length, 1);
    } else {
      assert.deepEqual(events.map(row => row.event), ['refused']);
      assert.equal(events[0].value.reason, 'Error: CONTROLLED_HELPER_REFUSAL');
      assert.equal(consoleRows.length, 1);
    }
    assert.equal(spawned, 1); // obsolete queued root never launches the helper
    result.push({ change, spawned, refused: consoleRows.length,
      initialized: events.filter(row => row.event === 'init').length });
  }
  console.log(JSON.stringify({ controlled_solid_bun_sdk: true, result }));
} finally { fs.rmSync(root, { recursive: true, force: true }); }
