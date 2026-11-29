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


## P1/P2 corrected source acceptance — reviewer/1

PASS exact837f819 source component, returned ina86c299. P1/P2 CLOSED; original
findings/raw failures above remain. Independent78focused component/config checks
and BOTH original reviewer regressions pass in frozen Git source; see
corrected-focused.log. Real pipe/barrier regression places a channel writer on
the existing output lock behind a partially failed ping response; both fail and
only init+partialping bytes exist. Every Wire response/notification now uses emit;
Output failure latch is set/rechecked under its existing lock, so queued writers
cannot append after stream damage. No new serialization framework.

Opt-in parser refuses --, option-value/prompt/unknown prefixes and invalid UUID
selectors, preserving explicit leading separate/equals forms and UUID SID/resume
prefixes. Supported ordinary flag-first form and conservative unknown boundary
are documented. No whole native argument/config resolver or new Core option;
broader native argv compatibility remains unclaimed. Normal native consent,
policy/eligibility and actual-parent metadata checks stay intact.

Changed-source Ruff check/format pass. Independently verified all95Git/wheel/sdist
runtime bytes; corrected-artifacts.json records exact artifact hashes. Inspected
executor2724Mac/9nativeexcluded/85.233853%actualbranches,29distribution/190cleanwheel
reports; those cohorts are executor evidence, not independent repeats here.
No capability/codec/common API/schema/dependency or owned-launch argv delta.
Source checkpoint accepted within existing manager phase, not wholeTASK027 or
native compatibility. OS/native boundaries remain mocked in product tests.

Manager explicitly clarified optional automatic Core-run development-channel
selection is not required. Legacy owned argv/fallback stays when effective entry
selection is unresolved. Supported non-strict explicit-MCP config is a possible
future convenience only where native policy permits; enterprise refusal/drop
prevents unconditional guarantee. mcp get health-checks and strict config would
suppress unrelated servers, so neither is a passive resolver shortcut. Do not
block ordinary explicit-native-opt-in candidate on that convenience or clone
native project/policy resolution. Direct SessionEnd/MCP EOF ordering, actual
eligibility/delivery/busy behavior and isMeta persistence remain explicit gaps;
no speculative codec change/new native or model execution is authorized.
