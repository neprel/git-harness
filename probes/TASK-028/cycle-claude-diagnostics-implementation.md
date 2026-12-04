# Same-observation Claude cycle failure facts

TASK-028, developer/1. Diagnostic source only, against independently accepted
`9fde28fce5b1299e494697689642314b7c1ae03c`. Manager authorized preserving the
already captured controlled cycle frame, existing cursor, original empty-input
subpredicates and cached current/probe facts before cleanup. Actual47249399398
remains NOT ACCEPTED (`2a30a162`); its original decisive frame was not retained.
This change does not identify its cause or select a guard/bootstrap correction.

## Change

`Cycle.frame` retains a sanitized copy of its existing last Claude capture.
It uses existing `controlled_view`: credential masking before the existing
40-row/120-column crop. Fixture project/HOME, UUID session labels and explicitly
labelled PIDs are masked too. Unknown controlled-screen text and blank spacing
remain available. The existing frame SHA identifies the original capture;
it is not a digest of the masked rows. No extra capture, key, terminal query,
logger or observer is introduced.

`claude_empty_input` retains facts using its existing cursor query. Its original
return expression and empty-frame short circuit remain intact. Empty or filtered
frames record null cursor and null unevaluated flags without querying a cursor.
The seven flags describe the same predicate operands, including operands after an
original short circuit; they are pure computations on the already obtained data.
The predicate's frame SHA distinguishes a filtered empty string from the prior
nonempty raw capture. Original cursor exceptions propagate unchanged; optional
fact failures do not change the guard result.

The existing failure artifact gains only `cycle_details`: last frame metadata,
controlled rows, empty-input facts, cached `last_current_error`, code and probe.
`cached_state: true` explicitly warns that these fields can come from different
iterations/harnesses. They do not prove an atomic current rejection reason.
The six original observation keys remain unchanged. The closed pure validator
can be compiled separately with `re`, without producer/fixture/product imports.
Repeated projection is idempotent. Invalid rows are unavailable with a status;
if JSON escaping makes the artifact exceed the unchanged16KiB bound, the whole
row list is explicitly `oversize`/null while scalar facts remain. No partial text
truncation is used to fit that bound. No whole private state is copied.

## Controlled counter and verification

Run from `works/`:

```
uv run --locked python ../probes/TASK-028/check_cycle_claude_observation.py
uv run --locked python ../probes/TASK-028/check_cycle_claude_diagnostics_source.py
uv run --locked pytest tests/unit/test_cycle_claude_observation.py -o addopts='' -q
uv run --locked pytest
```

[Counter](cycle-claude-observation.json) uses actual `Cycle.View`, its renderer,
`Cycle.frame` and the original guard with ordinary Python parent/child actors.
All five cases exit normally0; all child OS descriptors remain TTYs and no
terminal input is sent. Clean and separate Python-stderr warning cases pass the
original predicate. A shared exact Core-warning literal, a wrong cursor and a
blocked controlled modal fail with distinguishable retained facts. The blocked
modal preserves its actual captured rows while the predicate sees filtered empty
input and no cursor query. This establishes diagnostic usefulness, not actual
hosted warning timing, a Native-client behavior or a historical cause.

[Source controls](cycle-claude-diagnostics-source.json) restore the entire accepted
controller, capsule and generic publisher after removing only the optional
blocks/imports. Runtime, accepted standalone helper/Pi pump, profiles, pins,
provider, protocol, wire, deadlines, runner, workflow, requirements and dependencies
remain exact. [Verification](cycle-claude-diagnostics-verification.json) records
checks and limits. Eighteen new unit cases cover all seven false predicates,
short circuit, single cursor/no capture, original errors, masking/spacing, complete
artifact projection, invalid/oversize rows, cached values and collector isolation.

An initial focused test exposed a missing optional `re` import; it was added and
all18 cases passed. The source-control script initially referenced `cycle_wire.py`
instead of existing `cycle_wire.json`; that check path was corrected. Neither
failure required changing the guard or a test expectation.

No local Native client/version/help, inference, hosted dispatch/rerun, component
replay, support promotion or package rebuild. Runtime distribution bytes remain
unchanged (`bfe59637` wheel/`89b24523` sdist); prior111 exact runtime files in both
and29 distribution checks remain applicable. Owner root LICENSE `fac6b5d1...`
unchanged. Five qualified components remain accepted; shared cycle is pending,
TASK-028 stays WORK and TASK-016 remains held. Original independent source review
must precede a manager-selected single successor cycle.

## Original review: probe reproducibility correction

Reviewer found the initial source-control script depended on pre-add worktree
state: its tracked diff omitted new `cycle_observation.py`, and its LICENSE check
used the owner's intentionally dirty worktree bytes. Probe correction f9c4f2e9
compares BASE-to-HEAD revisions, includes the new module in its exact scope, and
verifies committed LICENSE bytes against baseline. It does not write owner LICENSE.
All eight controls pass in both the shared worktree and a clean git-archive
snapshot of committed f9c4f2e9, with identical results. The clean LICENSE differs
from the owner's dirty file as expected. The snapshot contains regular files
under works/specs/.github, LICENSE and this probe; unrelated historical probe
symlinks are excluded. It uses a Git-history pointer only for read-only show/diff,
without creating a repository/worktree or agent thread. Implementation/unit bytes
remain exact31ed3ae5; no repeated full suite or Native run is warranted. Earlier
executor source-control success was worktree-dependent, now explicitly corrected.
