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

## Exact independent preflight assessment — reviewer/1, 2026-11-30

PASS source3124af8/evidence591f8b4, manifestSHA256
b860039e1944a49f2e8bd155b5c5f93149fc989ceefa208b59f2e8b7b4999da2.
Independent22fake/HTTP/SQLite checks pass4.10s; Ruff lint/format5files pass.
All111 input hashes match current/exact591f8b4 Git bytes, including95runtime
files required only by reused renderer imports. Prior12 actual-inspection raw
file hashes and original failed setup driver remain unchanged. Reviewed private
Linux22checks/import-guard evidence and independently confirmed both preparation
containers absent. No reviewer container/native/client/API/model execution.
A review helper initially expected an inspect record in the import-only JSON;
that record was not present. The start record supplies its ID and current Docker
inspect independently confirms absence; no missing inspection was invented.

Re-read official [settings schema](https://antigravity.google/schemas/v1/settings.json):
Gemini provider/custom model URI, key/label selection and capability settings
match the proposed normal generated profile. Official
[troubleshooting](https://antigravity.google/docs/cli/troubleshooting) documents
AGY_CLI_DISABLE_AUTO_UPDATE=true. No ignored telemetry/account/policy override.
These are supported seams, not actual pin/runtime success claims.

One interactive TUI with one argv seed and at most one fixed Gemini reply; exact
model paths/key/last user content and concurrent response budget enforced. At
most one discovery GET, no response for unknown routes/query/model/body or extra
turn. No sender discovery inference or replacement conversation is implemented.
Only recognized current stable normal consent gets one Enter per modal; no
blind timers, sign-in or command/tool approval. Standard terminal query replies
are separate from prompt input. One EOF only after reply+verified Stop; Stop is
not native exit and forced fixture cleanup stays qualified.

Conditional metadata read occurs only in the live verified Stop hook: actual
parent/birth/cwd/executable pin/UUID/workspace, native-provided context and that
parent's loopback listener. Missing context means no read. Fixed pinned binary
get-conversation-metadata argv, exclusive attempt marker,1.5s read and bounded
in-memory capture; no send/new-conversation/token or raw reply persistence.
This verifies prerequisite predicates, not native endpoint/admission semantics.

Read-only SQLite backup exports schema/counts/wire metadata and exact controlled
seed/reply only; unknown1.5 fields remain unknown. No transcript-import, receiving
context or history compatibility claim. Separate physical/snapshot hashes retained.
Bounded redacted diagnostics are useful after prior opaque terminal observation.

Existing image456, networknone/no host mounts, Docker DNS127.0.0.1, unchanged
positive child isolation/audit and unprivileged tar transfer match the plan.
Loopback DNS is no external resolver/mock grant; audit still rejects attempted
non-loopback destinations.45s TUI/60s audit, hook3s, finite output/hooks/frames/
request limits and original owned cleanup/final container removal remain.
Any unknown frame/model URI/context/history or unexpected request is a qualified
result, not permission for a broader fixture/command. No original failed result
is relabeled. No optional extra API, new dependency/framework or product edits.

Ready for separate manager ONE finite execution authorization against exact
bytes into a fresh context-result. Reviewer preflightPASS is not execution
permission, adapter acceptance or automatic retry. Native0 during this review.
