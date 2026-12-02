// Product-source-only experiment. Node builtins and fakes, no native executable.
import { realpathSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { stripTypeScriptTypes } from 'node:module';
import { resolve } from 'node:path';

const root = resolve(import.meta.dirname, '../..');
let source = execFileSync('git', ['show', '9c8bd34a:works/src/git_harness/harnesses/opencode/plugin.ts'], { cwd: root, encoding: 'utf8' });
source = source
  .replace('import { Plugin } from "@opencode/plugin/tui"', 'const Plugin = { define: value => value }')
  .replace('import { registration } from "./registration.ts"', 'const registration = globalThis.fakeRegistration')
  .replace('__GIT_HARNESS_HELPER__', '[]')
  .replace('__GIT_HARNESS_PREPARE__', '["never-executed"]');
source = 'const process = globalThis.fakeProcess;\n' + stripTypeScriptTypes(source);
let prepared = 0, registered = 0, disposed = 0;
const directory = realpathSync(root + '/works');
globalThis.fakeProcess = { platform: 'darwin', arch: 'x64', env: {} };
globalThis.fakeRegistration = (_context, options) => {
  if (options.launchDirectory !== directory) throw Error('wrong actual launch');
  registered++;
  return { dispose() { disposed++; } };
};
globalThis.Bun = { spawn() {
  prepared++;
  return { stdout: JSON.stringify({ target: directory + '/private-test.json', launch_directory: directory }),
    stderr: '', exited: Promise.resolve(0), kill() {} };
} };
const plugin = (await import('data:text/javascript;base64,' + Buffer.from(source).toString('base64'))).default;
let location;
const context = { app: { version: '2.0.23' }, get location() { return location; } };
let failure;
try { await plugin.setup(context); } catch (error) { failure = error; }
if (!failure || prepared || registered) throw Error('expected pre-helper optional-location refusal');
location = { directory };
await Promise.resolve();
if (prepared || registered) throw Error('failed invocation unexpectedly restarted');
const cleanup = await plugin.setup(context);
if (prepared !== 1 || registered !== 1) throw Error('fresh ready-location setup did not reach bridge');
await cleanup();
if (disposed !== 1) throw Error('cleanup missing');
console.log(JSON.stringify({ result: 'reproduced', source_revision: '9c8bd34a', node_engine: process.versions.node, initial_optional_location_rejected_before_helper: true,
  later_actual_location_does_not_restart_failed_setup: true, fresh_ready_context_reaches_bridge: true,
  fake_prepare_calls: prepared, fake_registrations: registered, native_invocations: 0,
  actual_hosted_cause: 'not established by this source experiment' }, null, 2));
