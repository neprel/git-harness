# TASK-016 OpenCode initial readiness correction

Developer/1 submits the manager-authorized fixture-only correction against exact
current CI/source `d7a87018509b19b7013d57f51a37d97c44d02dc6`. Historical initial
check return/status/reason remain unretained; no UNKNOWN/transient cause is claimed.
Current CI is still waiting for Mac Native. No new push or Native run is performed.

## Result and scope

[Verification](verification.json), [six source controls](source-controls.json),
[Mac467PASS16.48s](mac-focused.log), [Linux467PASS10.88s](linux-focused.log), zero
skips. This includes29 new actual-function tests, with public `build_parser`
validation of the readiness probe budget, including very small remaining times.
Ruff/format334, acceptance map and dependency check pass. The own Linux container
used init/umask022/networknone/current accepted wheel offline/no-deps; both changed
source hashes match the host and the container is removed/absent.

The send fixture now observes public `check` until verified fullIDLE before its
first ordinary MESSAGE. It receives `start + 65` from the existing controller
start and never creates/resets a window. Each check's subprocess and public probe
budget is at most10s and the remaining existing time. Fixed decimal seconds use
stdlib Decimal because the public duration grammar requires a unit and disallows
scientific notation; no dependency or public interface change.

The original descriptor and owner-file bytes are captured before the existing
binding check and stay pinned before/after every observation. Native SID, agent,
target and harness must remain exact. Only a consistent successful/available/idle
report returns. Valid common UNKNOWN/BUSY/OFFLINE may be observed until the same
end; malformed, foreign, permanent nonready, expired and late success fail.
Only read-only check is polled; MESSAGE is never retried. The original successful
check/idle assertion remains, followed by all original exact MESSAGE content,
from/target, negative/uncertainty/queue/history/retirement, Native input/lifecycle,
cleanup and other timing gates. CLI's default subprocess10s remains for every
other call. All other tracked product tests/runtime, Claude/cycle, Native pins,
workflows, specifications, lock/dependencies and docs match d7.

Current activation source writes owner proofs before publishing the descriptor;
therefore this fixture's new capture does not rely on a missing-yet-valid proof
file. It does not replace Core/native ownership verification or change runtime.
The gap addressed is the old fixture entering exercise on descriptor existence,
then requiring full idle in just one observation. That source gap is not proof
of the physical reason for the current failed initial check.

## Reproduce without Native

From `works/`:

- `uv run --locked pytest tests/unit/test_opencode*.py tests/unit/test_native_isolation.py tests/unit/test_native_contexts.py -o addopts='' -q`
- `uv run --locked python ../probes/TASK-016/check_opencode_readiness_source.py`

The unit module compiles only selected fixture function ASTs and the original
exercise prefix through its first admission assertion. It never imports or runs
the controller top-level Native startup. Registration/binding/CLI/clock boundaries
are controlled; tests cover UNKNOWN/BUSY/OFFLINE=>IDLE, permanent nonready,
malformed, foreign owner/registration/IDs, late/expired, exception propagation,
original first-message content/no early message, original default10s and actual
public duration parsing/clamping. Whole-module source restoration protects all
remaining original oracles and budgets. Clean-archive source controls require a
read-only pointer to baseline Git history.

## Preserved prototype and setup history

[Initial13-case counter](candidate-counter.json) and
`../check_opencode_readiness_phase.py` retain the pre-implementation conceptual
counter. It compiles exact d7 exercise prefix through original first MESSAGE;
its CLI/registration/binding/clock are fakes. Baseline UNKNOWN fails; prototype
positive transitions pass and all nine negative cases have zero MESSAGE. Its
initial timeout argument omitted the public duration unit, so those fakes did
not prove actual CLI argv validity. The implemented fixture uses valid fixed
seconds, verified by the29 actual-function/public-parser cases before any Native
execution. Do not treat prototype-only argument spelling as the final source.

An initial source-control AST digest was generated under host Python3.9, whose
AST structure differs from Python3.13. The control now pins exact helper source
bytes and compares whole-module ASTs within the same interpreter. No product
oracle changed. Initial Linux setup chmod by root was refused because capabilities
were dropped and copied source was owned UID501; chmod as its actual owner fixed
the test workspace before any tests started. No guard/capability weakening.

Original coherent source/focused review and the complete current CI packet plus
independent assessment are required before the manager selects another head.
TASK-016 remains WORK; exact CI/build-only Release/workflow archive/owner handoff
gates remain open. Root owner LICENSE is preserved; no Native, image build,
full-suite/build replay, developer push/dispatch, Release or publication.
