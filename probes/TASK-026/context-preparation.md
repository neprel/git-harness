# First-use context preparation verification

PREPARATION ONLY. Native0/model0; no client was copied into preparation containers.
No product/runtime/configuration/registry/interface/dependency change. Earlier
inspection failures and all raw bundles remain unchanged. See context-preflight.md
for the exact proposed native scope and privacy/interpretation bounds.

Verification from works/:

```sh
uv run --locked pytest ../probes/TASK-026/test_context_preparation.py --no-cov -o addopts='' -q
uv run --locked ruff check ../probes/TASK-026/context_*.py ../probes/TASK-026/test_context_preparation.py
uv run --locked ruff format --check ../probes/TASK-026/context_*.py ../probes/TASK-026/test_context_preparation.py
```

Final source:22checks pass macOS3.13 (4.14s) and private Linux ARM image456
(4.20s). Ruff/format/diff checks pass. context-preparation-linux.json binds all
five Python source hashes and records exact Docker commands/results. Its
predecessor before the in-memory metadata-capture correction is separately
retained. All preparation containers were removed and absence verified.

The actual private Docker --dns127.0.0.1/resolv.conf setting was inspected in the
predecessor, with no host mount or outside network. Existing image456 supplies
tmux/strace/psutil; no package or image changes. Real Native/renderer/callback
behavior is not inferred from these fake-boundary checks.

Checks cover exact Gemini request/response framing and one-response concurrency
budget; unknown model/query/key/role/content refusal; no request-body/auth
export; normal private settings; explicit current consent/unsafe-dialog refusal;
redacted diagnostics; verified Stop before EOF; parent/birth/workspace/pin and
native-provided listener/ID predicates; exact read-only metadata argv/no retry;
no raw metadata-file persistence; conditional callback API execution; and a
read-only SQLite fixture with exact synthetic text while private fields stay
hash/type/count only and original DB bytes remain unchanged.

Initial cohort:3failed/14passed. One actual fixture-code bug called the
ipaddress.is_loopback boolean as a function; corrected to property access. Two
oracles wrongly forbade the word contents in allowed key names and equated a
normalized backup hash to the original physical file hash. Corrected those
oracles and separately labeled physical/snapshot hashes. Later22checks pass.
Initial Ruff line-length/format findings and an apply_patch context mismatch
were corrected before final verification. No Native replay or product edit.

The model URI, actual first-use UI, current hook environment, read-only native
API body and1.5.20 history remain unverified. Unsupported/unknown behavior must
be preserved, not silently substituted. Next step is exact source/manifest review
by original reviewer, then manager's finite scope before any Native execution.

## Frozen review snapshot

Source3124af8; context-manifest.json SHA-256
`b860039e1944a49f2e8bd155b5c5f93149fc989ceefa208b59f2e8b7b4999da2`.
All111inputs matchcurrent/Git, including95runtimefiles used only bythe reused
renderer module imports. context-import-preparation.json verifies actual image456
class imports with noNativeclient/callback/renderer process started; its sole
allowed OS prerequisite call is file -b onPython. Containerremoved/absenceverified.
Initial all-process guard correctly caught croniter's OS architecture probe;
that failed import record is preserved separately, then the bounded file-only
allowlist passed. An initial nonexistent license path was corrected to the
existing tests/support/LICENSE.session-migrate before container creation.
No dependency/runtime change or Native replay. Original reviewer exact preflight
and manager separate finite scope remain required.
