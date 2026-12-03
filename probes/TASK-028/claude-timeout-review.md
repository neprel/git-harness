# TASK-028 caught-timeout projection independent review

SOURCE REVIEW PASS — reviewer/1, exact0bb31ff1dae339a8bc4667f4426e23191e5e6235,
baselinee475fd3c. Manager-authorized test-only localization after actualf29c2f05.
No product runtime, workflow, support, isolation, pins, budget, input, parent
parser or Channels protocol change. No Native/task acceptance or new-run
permission; historical three failures remain.

Independently archived the full revision. From immutable snapshot works/:
uv run --locked pytest =>4429PASS/18NativeDeselected/61warnings/90.70%134.16s.
Focused timeout/targeted-failure/stdout133PASS0.68s. Ruff+format5PASS. Reproduced
all four whole-original AST reversals and unchanged direct subprocess counts;
source results in claude-timeout-review-source.json. Snapshot and private log
hashes in claude-timeout-review.json. No Native client invoked. No package check
needed for this change: every packaged runtime file is byte-identical to the
accepted source; only test runner/three fixture modules/unit tests changed.

Inspected both actual main catch paths: the same already-caught error is saved
first; each separately suppresses optional observe_timeout before the unchanged
optional metadata projection; normal cleanup and original return remain. Both
entrypoints and observer-failure paths are exercised by owning tests, preserving
exception/cause/private child report/result/cleanup and public privacy. Success
and non-Darwin/non-TimeoutExpired add nothing. No new command, process, clock,
source lookup or filesystem query occurs in the timeout helper.

Only fixed command-kind/operation codes, finite bounded ceil(timeout*1000) and
nearest fixed-basename project caller/line are exported. Unknown shapes remain
null; no raw argv/path/payload/stdout/stderr/exception representation is added to
public reports. Exact list/string types and128argument bound avoid arbitrary
stringification. Direct existing traceback traversal is capped64; truncated
nearest-caller evidence becomes unknown. Basenames are diagnostic labels, not
authority. Stdout adds exactly five numeric keys (18numeric/34bool), preserving
3cases/4frames/16KiB and original output failure semantics. Future collection
must use this executed schema; finalized historic collections remain unchanged.

No findings against approved scope. Exact nearest caller identifies the fixture
wrapper site, not an automatically inferred Native phase/root cause. Unknown
operation within a known command kind is permitted and remains unknown. The
new classifier cannot reconstruct discarded prior exception fields. No guessed
Pi/Bun environment repair is included. All prior Claude FAILs/source61eb/four
component acceptances remain; cycle actual gated Claude/TASK028WORK/TASK016held.

Separate read-only Channels lead was sent to developer: serve starts a total
publication budget before ready, and consume independently enforces initial/
not-ready and partial-frame deadlines. Delayed initialization work must account
for both and preserve EOF/cancellation/partial-frame bounds; this trace neither
selects a timeout change nor establishes actual471633 causality. Manager owns
that separate concrete scope/requirements decision. Reviewer product untouched.
Task append remains unstaged for peer metadata ownership; LICENSE/AGENTS/peer
changes preserved.
