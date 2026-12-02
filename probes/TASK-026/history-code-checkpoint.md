# Private Antigravity history code checkpoint

Source checkpointdeb77bb.

Manager authorized source/code adaptation; no new owner/native permission was
requested or consumed. Product files are only under works/; codecs are PRIVATE
and no Antigravity adapter/capability/CLI choice has been registered.

## Implemented subset and provenance

works/src/git_harness/harnesses/antigravity/history.py and wire.py adapt reviewed
MIT upstream formats/antigravity.py atfefb719088dc0157b16f071065daa30434a0b980.
Notices include original copyright/license and explicit modifications; product
THIRD_PARTY_NOTICES updated, root LICENSE untouched. No runtime upstream import,
additional dependency or proprietary runtime code copied.

Read caller-owned immutable SQLite backup bytes in memory, validate integrity/
exact captured columns/session-trajectory identity/contiguous row indices/types,
validate protobuf envelope against row type/status, and decode only user14/
payload19/text2 and assistant15/payload20/text1. Completedstatus3 only; checkpoint
holds before an unfinished/mutable step. Native cursor binds session/trajectory
and ALL exact prefix row values, including native metadata, not text equality or
SQLite page bytes. Rewind/replacement/changed prefix conflicts. Repeated equal
text remains distinct canonical events with native-index provenance. Unknown
steps/message fields/metadata are omitted with content-free counters, not private
thinking/config flattened into portable messages. Supported text is UTF-8.

serialize_candidate builds only fresh bytes in memory. Explicit fresh conversation/
trajectoryUUIDs, absolute workspace and aware timestamp; deterministic candidate
message identities. Known text wire envelopes and captured column layout match
the observation. Metadata construction/trajectory4-source17/projectID follow MIT
upstream1.1.16/1.4.12 and remain UNVERIFIED for native1.5.20 loading. It does NOT
install files, modify a profile, authorize native writers or register WRITE_HISTORY.
Tools/images/compaction, opaque history_context, complete native selection state,
Core import/recovery/projection receipts and all runtime integration remain
unsupported/unimplemented. Omissions are explicit; no lossless/fullcodec claim.

Isolated fixture reconstructs captured schema and known synthetic text fields from
84c63f4 semantic-result terms.json; its source SHA is recorded. It is NOT retained
original native database bytes, and roundtrip does not prove native continuation.

## Verification

From works/:

```
uv run --locked pytest tests/unit/test_antigravity_history.py --no-cov -o addopts='' -q
uv run --locked ruff check src/git_harness/harnesses/antigravity tests/unit/test_antigravity_history.py
uv run --locked ruff format --check src/git_harness/harnesses/antigravity tests/unit/test_antigravity_history.py
uv build --no-sources --out-dir /tmp/task026-history-final-dist
```

22macOS3.13 testsPASS/0.13s, RuffPASS;22privateLinuxARM3.12PASS (exact stdout/
commands/isolation in history-code-linux.json). Source-only manifest
09b592a61aea28cddd773921c9420031bdfce1f095a5531866422ea7e0518ccf/158inputs,
all152prior bindings unchanged. Native0/no binarycopy; preparation container
removed/absenceverified. No unchanged fullcohort/native tests replayed.

Tests: exact captured column schema; ordered synthetic text; Unicode/multiline/
repeated identity; deterministic candidate; incremental cursor/rewind/metadata
mutation; incomplete-step holding; storage/envelope/identity/schema conflict;
unknown/private content omissions; noncanonical/truncated/overflow/group wire;
duplicate singular text refusal; invalidDB conflict; image/tool/timestamp losses;
no source mutation and no registered runtime capability.

Wheel+sdist built and imported FROM exact wheel, new modules/MITnotice present,
tests/probes excluded. history-package-check.json retains hashes:
wheelbc1447bbb27690bfe5706a81ee1130b6318281efd11b41130ad4872e4e01c2ac,
sdistf5aabc81a1683e142ebdac0dbbec39f729761e33fd3b43dbde44d09280a03fc6.
Initial build command used uv run build (no such executable); corrected to uv build.
Initial lint string formatting fixed;22behavior tests pass. No release/publish.
Full portable coverage/build acceptance remains due after actual adapter scope;
this focused source/code checkpoint does not close TASK-026.

## Proposed next native continuation (not execution authority)

After original source/code review, prepare ONE exact-ID ordinary-TUI receiving
case in private generated state, not an onboarding experiment or headless import.
Serialize a NEW candidateUUID/trajectory with priorUSER_A/ASSISTANT_B, exclusively
publish only fresh candidate selection state after source review, preserve source
bytes/canonical prefix, then launch pinned agy --conversation exactUUID. Ordinary
native consent stays; no user profile/current conversation is touched. Receiving
TUI must show/load that exact history; one controlled APPEND_C, one local positive
REPLY_D at exact model, request must contain priorA/B and currentC, and Native
SQLite must retain prefix then ordered newUSER/assistant. A callback/transcript
alone is insufficient. Unknown input layout or loading failure refuses input.

Before that case can be execution-ready, source must settle the candidate's
complete1.5.20 metadata/index requirements and fresh Core writer/admission boundary;
this checkpoint supplies bytes-only candidates, not an installer. Do not blindly
reuse cache/picker formats from1.4.12. Native local-control discovery stays a
separate source prerequisite for existing-TUI transport, not a guessed endpoint.

Preserve same isolation/full audit/time/request bounds. A future explicit scope
may assess two known negative-only auxiliary requests because actual runtime
issued two; do not change the current<=1 cap or suppress prior overall failure.
No native replay is currently authorized. Once requirements are source-bound,
submit exact finite script/matcher/cleanup preflight to original reviewer and
manager rather than ask owner again for already-approved history implementation.

## Independent partial source/code review — reviewer/1, 2026-11-30

Qualified checkpointdeb77bb accepted for continued implementation, not TASK-026
completion or native capability. Independent22focused tests/Ruff PASS; all158
input hashes/152 prior bindings verified. Reproduced Go metadata from pinned ELF
as data only; retained100 sparse bytes match ELF load segments and hashes.
Decoded both os.Getenv calls, CBNZ over the missing-LS path to0xaca0854 and
os.Exit at0xaca084c. This supports only the recorded command-path limitation;
no broader local-service impossibility or Close/End inference is accepted.

Reviewed private SQLite/wire code, prefix validation, pending-step hold, typed
message identities and content-free omission counters. Captured fixture columns
match actual semantic-result metadata. Reconstruction/roundtrip remain distinct
from native loading; candidate metadata and complete selection state still need
native verification. No installer/Core capability/registry entry is introduced.
Known omitted tools/images/context and full adapter integration remain open.

Exact wheel/sdist hashes match recorded package check; modules and complete MIT
notice are in the wheel, tests/probes excluded, imports independently resolve
from that exact wheel. Preparation container independently absent. ReviewerNative0,
no host native commands, no product edits. Initial package-check assertion used
uppercase Antigravity against a lowercase path in the notice; corrected that
review assertion and independently verified actual notice bytes/import origin.

Current-docs recheck in source-checkpoint.md adds a simpler unresolved lead:
properly enabled native-managed sidecar configuration has not been exercised.
App-only badge and missing hook env must not be treated as proof that ordinary
CLI sidecar startup/injection is impossible. Assess documented config before
expanding backend investigation. No native continuation authorization here.
