// Actual extension platform/version guard only. No imports, native SDK or process.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { resolve } from 'node:path';
const file = resolve(import.meta.dirname, '../../works/src/git_harness/harnesses/pi/extension.ts');
const source = stripTypeScriptTypes(readFileSync(file, 'utf8'));
const start = source.indexOf('export default function (');
const end = source.indexOf('let current', start);
assert.ok(start >= 0 && end > start);
const guard = new Function('process', 'VERSION', 'return (' + source.slice(start, end).replace('export default ', '') + '})');
for (const [platform, arch, version, allowed] of [
  ['linux', 'arm64', '0.80.6', true], ['darwin', 'x64', '0.80.6', true],
  ['linux', 'x64', '0.80.6', false], ['darwin', 'arm64', '0.80.6', false],
  ['win32', 'x64', '0.80.6', false], ['darwin', 'x64', '0.80.7', false],
]) {
  await test(`${platform}/${arch}/${version}`, () => {
    const call = guard({ platform, arch }, version);
    if (allowed) assert.doesNotThrow(() => call({}));
    else assert.throws(() => call({}), /requires the pinned Linux ARM or macOS Intel 0.80.6/);
  });
}
