// Actual product TS + actual registration entry guard; controlled native host fakes.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, realpathSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { resolve } from 'node:path';

const root = resolve(import.meta.dirname, '../..');
const directory = realpathSync(root + '/works');
const other = realpathSync(root);
const product = readFileSync(root + '/works/src/git_harness/harnesses/opencode/plugin.ts', 'utf8');
const registration = stripTypeScriptTypes(readFileSync(root + '/works/src/git_harness/harnesses/opencode/registration.ts', 'utf8'));
const start = registration.indexOf('export function registration(');
const end = registration.indexOf('const target = options.target', start);
assert.ok(start >= 0 && end > start);
const guard = new Function('realpathSync', registration.slice(start, end).replace('export function', 'function') + '\n}\nreturn registration;')(realpathSync);
let sequence = 0;

async function fixture({ ready = true, hold = false, response = {}, platform = 'darwin', arch = 'x64', version = '2.0.23', cleanupThrows = false } = {}) {
  const counts = { prepare: 0, bridge: 0, cleanup: 0, dispose: 0, kill: 0 };
  const roots = [], timers = [], errors = [];
  let active, location = ready ? { directory } : undefined, finish;
  const env = {
    process: { platform, arch, env: { PRIVATE_FIXTURE: 'owned' } },
    console: { error: message => errors.push(String(message)) },
    createRoot(fn) {
      const record = { disposed: false, effects: [] };
      roots.push(record); active = record;
      try { return fn(() => { record.disposed = true; }); }
      finally { active = undefined; }
    },
    createEffect(fn) {
      const record = active;
      record.effects.push(fn);
      queueMicrotask(() => { if (!record.disposed) fn(); });
    },
    setTimeout(fn, ms) { const timer = { fn, ms, cleared: false }; timers.push(timer); return timer; },
    clearTimeout(timer) { timer.cleared = true; },
    registration(context, options) {
      // Execute the unchanged product guard, without starting its native witness.
      guard(context, options);
      counts.bridge++;
      assert.equal(options.launchDirectory, directory);
      assert.equal(options.environment.PRIVATE_FIXTURE, 'owned');
      options.observe('init', { cleanup: async () => { counts.cleanup++; if (cleanupThrows) throw Error('fixed cleanup refusal'); } });
      return { dispose() { counts.dispose++; } };
    },
    Bun: { spawn(_arguments, options) {
      counts.prepare++;
      assert.equal(options.cwd, directory);
      assert.equal(options.stdin, 'ignore');
      const exited = new Promise(resolve => { finish = resolve; });
      if (!hold) finish(response.code ?? 0);
      const value = response.raw ?? JSON.stringify({ target: directory + '/fixture.json', launch_directory: directory, ...response.value });
      return { stdout: value, stderr: '', exited, kill() { counts.kill++; } };
    } },
  };
  globalThis.opencodeFixture = env;
  let source = product
    .replace('import { Plugin } from "@opencode/plugin/tui"', 'const Plugin = { define: value => value }')
    .replace('import { createRoot, createEffect } from "solid-js"', 'const { createRoot, createEffect } = globalThis.opencodeFixture')
    .replace('import { registration } from "./registration.ts"', 'const registration = globalThis.opencodeFixture.registration')
    .replace('__GIT_HARNESS_HELPER__', '["fake-helper"]')
    .replace('__GIT_HARNESS_PREPARE__', '["fake-prepare"]');
  source = 'const { process, console, Bun, setTimeout, clearTimeout } = globalThis.opencodeFixture;\n' + stripTypeScriptTypes(source) + '\n// case ' + sequence++;
  const plugin = (await import('data:text/javascript;base64,' + Buffer.from(source).toString('base64'))).default;
  const context = { app: { version }, get location() { return location; } };
  return {
    setup: () => plugin.setup(context), counts, timers, errors,
    finish: code => finish(code),
    location(value) { location = value; },
    flush() { for (const record of roots) if (!record.disposed) for (const effect of record.effects) effect(); },
  };
}
const settle = () => new Promise(resolve => setImmediate(resolve));

await test('ready immediate returns owned cleanup and attaches exactly once', async () => {
  const f = await fixture(); const cleanup = f.setup();
  assert.equal(typeof cleanup, 'function');
  await settle();
  assert.equal(f.counts.prepare, 1); assert.equal(f.counts.bridge, 1);
  f.flush(); f.flush(); await settle();
  assert.equal(f.counts.prepare, 1);
  assert.deepEqual(f.timers.map(t => [t.ms, t.cleared]), [[5000, true]]);
  const first = cleanup(); assert.equal(cleanup(), first); await first;
  assert.equal(f.counts.cleanup, 1); assert.equal(f.counts.dispose, 1);
});
await test('initially missing becomes actual-ready after setup returns; exactly one prepare', async () => {
  const f = await fixture({ ready: false }); const cleanup = f.setup();
  await settle(); assert.equal(f.counts.prepare, 0);
  f.location({ directory }); f.flush(); await settle();
  assert.equal(f.counts.prepare, 1); assert.equal(f.counts.bridge, 1);
  f.flush(); await settle(); assert.equal(f.counts.prepare, 1);
  await cleanup();
});
await test('never ready and disposed before readiness launches nothing', async () => {
  const f = await fixture({ ready: false }); const cleanup = f.setup();
  f.flush(); await settle(); await cleanup();
  f.location({ directory }); f.flush(); await settle();
  assert.equal(f.counts.prepare, 0); assert.equal(f.counts.bridge, 0); assert.equal(f.timers.length, 0);
});
await test('dispose before initial reactive effect launches nothing', async () => {
  const f = await fixture(); const cleanup = f.setup(); await cleanup(); await settle();
  assert.equal(f.counts.prepare, 0); assert.equal(f.counts.bridge, 0);
});
await test('dispose during prepare kills owned child and rejects stale successful completion', async () => {
  const f = await fixture({ hold: true }); const cleanup = f.setup(); await settle();
  assert.equal(f.counts.prepare, 1); const closed = cleanup();
  assert.equal(f.counts.kill, 1); f.finish(0); await closed; f.flush(); await settle();
  assert.equal(f.counts.bridge, 0); assert.equal(f.counts.prepare, 1); assert.equal(f.timers[0].cleared, true);
});
for (const value of [{ directory: other }, undefined]) {
  await test('inflight actual context changed/disappeared is refused by unchanged registration guard: ' + Boolean(value), async () => {
    const f = await fixture({ hold: true }); const cleanup = f.setup(); await settle();
    f.location(value); f.finish(0); await settle();
    assert.equal(f.counts.bridge, 0); assert.ok(f.errors.some(e => e.includes('unverified OpenCode version or launch context')));
    f.location({ directory }); f.flush(); await settle(); assert.equal(f.counts.prepare, 1); await cleanup();
  });
}
for (const response of [{ code: 1 }, { raw: 'bad json' }, { value: { launch_directory: other } }, { raw: 'x'.repeat(65537) }]) {
  await test('prepare refusal stays one attempt with unchanged frame/target guards: ' + Object.keys(response)[0], async () => {
    const f = await fixture({ response }); const cleanup = f.setup(); await settle();
    assert.equal(f.counts.prepare, 1); assert.equal(f.counts.bridge, 0); assert.equal(f.errors.length, 1);
    f.flush(); await settle(); assert.equal(f.counts.prepare, 1); await cleanup();
  });
}
await test('existing prepare5000 timer kills and refuses without retry', async () => {
  const f = await fixture({ hold: true }); const cleanup = f.setup(); await settle();
  assert.equal(f.timers[0].ms, 5000); f.timers[0].fn(); assert.equal(f.counts.kill, 1);
  f.finish(1); await settle(); assert.equal(f.counts.bridge, 0); assert.equal(f.errors.length, 1);
  f.flush(); await settle(); assert.equal(f.counts.prepare, 1); await cleanup();
});
for (const options of [{ platform: 'win32' }, { arch: 'arm64' }, { version: '2.0.24' }]) {
  await test('exact platform/version refusal before resources: ' + JSON.stringify(options), async () => {
    const f = await fixture(options); assert.throws(() => f.setup(), /requires the Linux or macOS Intel OpenCode 2.0.23/);
    assert.equal(f.counts.prepare, 0); assert.equal(f.counts.bridge, 0); assert.equal(f.timers.length, 0);
  });
}
await test('existing Linux ARM branch uses same immediate-context lifecycle', async () => {
  const f = await fixture({ platform: 'linux', arch: 'arm64' }); const cleanup = f.setup(); await settle();
  assert.equal(f.counts.bridge, 1); await cleanup();
});

await test('captured cleanup refusal still disposes once and is not retried', async () => {
  const f = await fixture({ cleanupThrows: true }); const cleanup = f.setup(); await settle();
  const closing = cleanup(); await assert.rejects(closing, /fixed cleanup refusal/);
  assert.equal(cleanup(), closing); f.flush(); await settle();
  assert.equal(f.counts.cleanup, 1); assert.equal(f.counts.dispose, 1); assert.equal(f.counts.prepare, 1);
});
