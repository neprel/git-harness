// Fixture-only native SDK producer; never edit an owner profile or raw transcript.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const [sdk, file] = process.argv.slice(2);
const { SessionManager } = await import(pathToFileURL(sdk).href);
const session = SessionManager.open(file);
const error = session.appendMessage({
  role: 'assistant', content: [], api: 'openai-completions', provider: 'fixture',
  model: 'test', stopReason: 'error', errorMessage: 'Synthetic empty error',
  timestamp: Date.now(),
  usage: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, totalTokens: 0,
    cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 } },
});
const edit = session.appendContextEdit(error, null);
assert.equal(session.getEntry(error).message.content.length, 0);
assert.equal(session.getEntry(edit).replacement, null);
assert.equal(session.getEntry(edit).targetId, error);
assert.equal(session.getLeafId(), edit);
console.log(JSON.stringify({ native_context_edit: true }));
