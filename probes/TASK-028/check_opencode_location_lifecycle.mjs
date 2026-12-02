// Exact source scopes; no native executable or helper is invoked.
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
const root = resolve(import.meta.dirname, '../..');
const path = 'works/src/git_harness/harnesses/opencode/plugin.ts';
const source = readFileSync(root + '/' + path, 'utf8');
const old = execFileSync('git', ['show', '9c8bd34a:' + path], { cwd: root, encoding: 'utf8' });
const lines = text => text.split('\n').map(x => x.trim()).filter(Boolean).join('\n');
const before = old.slice(old.indexOf('const child = Bun.spawn'), old.indexOf('    let cleanup:'));
let after = source.slice(source.indexOf('const child = Bun.spawn'), source.indexOf('      if (disposed) return'));
after = after.replace('      preparing = child\n', '').replace('        preparing = undefined\n', '');
assert.equal(lines(after), lines(before));
const bridgeCall = text => text.match(/registration\(context,[\s\S]+?\n\s*\}\)/)[0];
assert.equal(lines(bridgeCall(source)), lines(bridgeCall(old)));
const guard = text => text.slice(text.indexOf('    if ('), text.indexOf('      throw Error'));
assert.equal(lines(guard(source)), lines(guard(old).replace(' || !context.location', '')));
assert.ok(source.includes('const launch = realpathSync(location.directory)'));
assert.ok(source.includes('const environment = { ...process.env }'));
const changed = execFileSync('git', ['diff', '--name-only', '9c8bd34a', '--', 'works/src', 'works/scripts', '.github/workflows', 'works/tests/support', 'works/tests/native/test_opencode.py', 'works/tests/native/opencode/cases_controller.py', 'works/tests/native/opencode/cases_fixture.ts'], { cwd: root, encoding: 'utf8' }).trim().split('\n');
assert.deepEqual(changed, [path]);
console.log(JSON.stringify({ result: 'passed', base: '9c8bd34a', prepare_block_exact_after_ownership_refs_removed: true,
  version_platform_guard_exact_except_deferred_actual_location: true, existing_registration_call_exact: true,
  actual_canonical_location_and_environment_capture_retained: true, only_product_delta_is_plugin_lifecycle: true,
  scripts_workflows_support_other_native_fixtures_unchanged: true, native_invocations: 0 }, null, 2));
