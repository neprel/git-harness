# TASK027 source checkpoint802ee42 — corrections required

Reviewer/1 independently inspected the four Claude modules/configuration/routing
and related portable tests from frozen802ee42.166focused checks pass, but both
new reviewer source regressions fail; see counterexamples.log and
[test_counterexamples.py](test_counterexamples.py). No Claude/native/model run or
product code edit by reviewer. Task remains with original developer/source phase.

P1: failed response output does not poison the stream. Wire.receive writes
initialize/ping/unknown-method replies directly; only Wire.channel marks failed
and clears ready on output error. Repro: initialize, initialized, partial ping
response raising BrokenPipeError, then channel input. The source emits a THIRD
frame and remains ready after the failed second frame. In real two-thread child,
an ingress writer already waiting on the serialized output lock can run after
that failure before main shuts down. Appending to a partial JSON line corrupts
MCP framing. Poison ALL response/notification output failures, with queued writers
checking the failed state after acquiring the existing serialization lock; clear
readiness and do not write another frame. Add a meaningful response-failure/queued
writer regression. This is the declared strict NDJSON/fail-closed behavior, not
an extra protocol/framework requirement or admission acknowledgement.

P2: raw argv matching crosses native option boundaries. opted_in(['/claude','--',
'--dangerously-load-development-channels=server:git-harness']) returns True, though
that last argument is a positional prompt, not selection. The standard
[Commander option contract](https://github.com/tj/commander.js/blob/master/Readme.md#options)
defines -- as the end of options; the pinned CLI consumes parsed native options.
Thus a configured MCP child could treat literal prompt text as opt-in and publish
an endpoint while native Channels is not selected, silently losing later input
instead of leaving no-attempt fallback. Respect the native option terminator and
other supported argument-value boundaries; ambiguous selection stays unverified.
Do not expand this into a full native configuration resolver. Existing valid
separate/equals opt-in forms and absent-selection refusal must remain tested.

The rest of the source remains a bounded candidate, not native support:
actual OS/native capture boundaries are mocked; positive rollout/eligibility,
busy admission, direct SessionEnd/MCP EOF lifecycle and channel isMeta persistence
are still unverified. No codec/capability/API/schema change is justified here.
Original012/025 owned fallback/history receipts remain the required baseline.
Return exact corrections/source checks to original reviewer before native scope.

Owned-run selection decision is separate and OPTIONAL. Manager clarified that
unconditional Core-run dev opt-in is not required. Keep legacy argv/fallback for
unresolved effective selection and review explicit-native-opt-in candidate now.
Independent pinned/static/official checks establish:
- project entry alone can be shadowed by local/managed scope;
- mcp get health-checks approved servers, so it is not a passive lookup;
- non-strict --mcp-config may select an exact managed entry where native policy
  permits, preserving unrelated names, but enterprise-exclusive config can refuse
  or drop it before onboarding. It is not an unconditional ownership guarantee;
- --strict-mcp-config would suppress unrelated configured servers, so do not add
  it merely to avoid the resolver question.
See reviewer-mcp-* reports and ../explicit-config-source.md. No full resolver clone,
project-key guessing, policy override or second native lookup process is needed
for this phase. Future automatic convenience wiring needs a simple proven native
selection path; its absence must not block the existing-TUI Channels work.
