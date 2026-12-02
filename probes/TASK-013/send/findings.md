# TASK-013 native queue admission checkpoint

Product `b4a45d715ba03c03c0bfb839f87ada48b6197832`; initial sender21d8e586;
documentation-onlydb2d6cf3 changes no src/tests/workflow bytes. This implements
FEATURE-003 message and FEATURE-006 lifecycle with approved CHANGE-004 ownership.
The manager/reviewer clarified that exact native SID/real receipt plus fresh same
immutable CURRENT proof immediately before/after the bounded call under Core's
target lock is sufficient given monotonic native retirement. No new native/Core
label field, broker, auth payload, dependency or common contract is introduced.

Public Linux capabilities now include SEND. The owning package reuses captured
backend PID/birth/UID/auth construction for probe/send, never caller auth. Sender
checks expected owner/session/launch against the full captured typed enrollment,
freshly verifies current, makes ONE existing native Client.queue call, then checks
backend birth/liveness and fresh same current binding. Unknown/revoked/missing
postproof, transport failure or ambiguous real receipt returns uncertain without
retry/fallback. Existing API code verifies PID/version/location/exact SID/text and
native receipt ID/time. Busy probe declares the verified native safe queue. No
launch or service discovery is performed during probe/send; native API payload
stays text+delivery queue. Native state changes cannot be reported accepted.

## Required lifecycle corrections

Preparing the actual retirement test found that the public shutdown callback read
current at late disposal; home can have no current activation. The bridge now
creates a callback for the actual enrolled receipt when init completes. The public
plugin retains it and captures it before awaiting disposal cleanup. It never
selects a later owner from today's descriptor/current view. Retirement serializes
cleanup of THAT activation after its owned init, before successor init, preserving
the approved old-trigger barrier. A failed/unknown cleanup does not bypass Core
ownership/worker checks. The helper keeps one native startup environment snapshot.
These are private in-memory callback/spawn details; wire/proof fields are unchanged.

Ordinary actual-TS/Bun fixture uses the product bridge with only Solid's scheduler
and helper exchange stubbed. Current callback succeeds; after home/current-none,
auto retirement and captured callback both answer revoked for the exact old view;
missing/replaced endpoint returns unknown and refuses cleanup. Six owned helpers
retain startup FILE despite later parent-env mutation. Original unchanged endpoint
fixture also passes. The new fixture against exact21d8e586 fails because receipt
callback is absent; original control/final results are preserved. This is not
native origin or native platform evidence.

## Actual installed native SEND evidence

`native-send-second/` PASSES exactb4a45d7 wheel/source. Existing fixture image
51c96ebc/provision23e4660 is explicitly overlaid; binary2.0.23 ARM hash/unchanged
lock and source pin0fd7e282 remain as earlier evidence. Foundation60a77e20,
fresh positive child syscall audit, IPv4/IPv6/DNS denial, metadata-only full trace,
no network/mounts and owned-container removal are mandatory and pass.

The controller imports the private installed wheel with-I, installs the real
public plugin through public CLI config, and starts one explicit native backend
and one actual resumed TUI. A separate fixture plugin only drives an official
home route transition at a controlled point; it grants no Core authority.

- Real public CLI idle message with valid OFFLINE --from succeeds0. Native export
  preserves exact absolute sender envelope, Unicode, multiline text and quotes.
- A fixed local mock main response is held. Public check reports busy. Real public
  CLI busy queue admission succeeds0 in0.319s; provider count stays1→1 before release.
- A real1h background timer starts via installed public CLI and publishes a running
  verified owned record. It cannot tick during the test.
- For deterministic transition uncertainty, the test wraps only native_client's
  queue RETURN boundary: the real native API request and real accepted receipt
  complete first, then the fixture routes the actual TUI home and obtains fresh
  REVOKED for the same captured enrollment. The unmodified packaged sender's own
  post-check returns uncertain; real message command/Core lock returns5. Exactly
  ONE actual API attempt is observed. The wrapper supplies no fake receipt/proof
  and adds no product endpoint/protocol. This is a controlled native transition,
  not a claim to have probabilistically reproduced an uninstrumented network race.
- Retired activation cleanup stops/removes only its real owned timer. Registration
  and ownership bytes stay unchanged; no canonical history is enabled.
- After releasing the fixed response, official native export shows exactly THREE
  original user inputs once, including the uncertain admission. This demonstrates
  why uncertain results must never retry. Provider calls3, no rejections or paid
  inference. TUI exits0; backend remains alive, then stdin EOF exits0. No force.

Queued receipt is admission, not wake/processing evidence. No native macOS,
run/history/public child-view policy or full TASK-013/018 acceptance follows.
Previous public-wiring42e71ab qualified acceptance70ac72d remains separate.

## Preserved failures

First native SEND run at the SAME product/wheel accepted idle CLI0/provider1,
then timed out at timer startup in the fixture10s wait. It did not continuously
read animated TUI output while blocking on CLI subprocesses. The failed run/exact
script remain native-send-first/ and native-send-first-exact.py, including forced
owned TUI cleanup (FAILED), server0/audit/provider-clean/container removal. No
busy/transition pass is inferred. The second fixture adds a bounded joined PTY
drainer and timer diagnostic log, with unchanged product/wheel/timeouts. It passes;
11,262 TTY bytes drain during0.587s timer startup. This supports the fixture I/O
explanation but does not relabel or erase the first failure.

First Linux portable suite at21d8e586 failed one existing valid-proof manual-stop
case. processes.py was unchanged. Both proof variants pass in three isolated
repeats (6 cases) at exact21, and final full suite atb4 passes. Cause is unconfirmed;
no stop behavior or timeout was relaxed. Failure, isolation driver/logs and final
suite are preserved. Child-view/root policy question remains with manager; no
root-only filter, new policy probe or guessed constraint was added.

## Verification and reproduction

1471 portable checks pass on macOS3.12.13 and LinuxARM3.12.12, zero skips/one
native deselection. Actual branch coverage85.367595%/85.581727%.102 focused sender/
API/witness/interface tests pass. Ruff/format/workflow lint, builds and29 distribution
checks pass. All55 Python/TS package bytes match final native overlay, documented
wheel and sdist. Native wheel SHA60f8bde50eccf637c29da8f9321909d2385df13154c2edfbc4259cf18b364743;
documented wheel differs only for README metadata, recorded separately. Exact
hashes/versions/platform and native measurements are in verification.json.

From works/ use uv run --locked pytest; Ruff/format; scripts/lint_workflows.py;
uv build; scripts/verify_distribution.py. Reproduce Linux with existing driver and
exactb4 revision/unused absolute output. For an authorized isolated native replay,
rebuild exactb4 wheel, then:

```
uv run --locked python ../probes/TASK-013/send/generate.py b4a45d715ba03c03c0bfb839f87ada48b6197832
uv run --locked python ../probes/TASK-013/run-native-probe.py native-send.py UNIQUE-UNUSED-DESTINATION
```

Generator checks wheel source bytes against commit before freezing source/wheel/
controller/route fixture. Do not substitute a documented-wheel hash for the exact
native-tested wheel. All executor checks/containers ended; native resource clear.
Task stays work/incomplete; original reviewer assesses this scoped component.
Owner AGENTS.md/LICENSE and earlier evidence remain untouched.
