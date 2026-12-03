# Bounded Channels startup composition — proposal for original review

Developer/1, TASK-028, 2026-12-03. Manager requested this concrete proposal before
product edits. Baseline runtime remains accepted61eb/a18; timeout diagnostics
0bb31ff1 independently SOURCE ACCEPTED098e91e5. No Native run authorized here.

Proposed implementation changes ONLY `channel_server.serve`:

```python
timeout = duration(DEFAULTS.timeout)
budget = Budget(2 * timeout)  # explicit overall readiness cap
try:
    while not wire.ready.wait(min(0.1, budget.remaining())):
        if stopped.is_set():
            return
    if stopped.is_set():
        return
    budget = Budget(timeout)  # one publication budget, never reset on retry
    # Original Ingress construction, capture, publication and serving follow.
```

The proposed readiness cap is30 seconds with the current DEFAULT15; after actual
Wire.ready, capture/publication share ONE fresh DEFAULT15. It is an explicit
finite allocation, with aggregate logical startup allowance at most3*DEFAULT45,
not a claim about hard process scheduling/teardown wall time or a new public SLA.
Do not describe30 as exhaustive coverage of two MCP frames: actual consume also
bounds the initialize RESPONSE output separately and resets on completed input.
Reviewer counter initialize14/output8/initialized32 is consume-legal but still
refused by this30 cap. That known limit is retained in the proposal. No hosted
failure is attributed to this schedule or to consent latency.

`channel_wire.consume` is unchanged: initial/partial input bounds, per-complete-
frame reset, output deadline, invalid/order checks, partial EOF refusal, normal
EOF and post-ready idle handling remain. Normal initialized is required; ready
is never synthesized from configuration, consent shortcuts or a frame label.
No Native/parent/capture/Ingress query before ready. The post-wait stopped check
prevents ingress construction if EOF/cancellation raced with readiness. Existing
main stopped/wire.failed handling, bounded join, no cleanup authority on MCP EOF,
and every capture/publication/session/owner guard remain unchanged. Capture and
publish receive only the decreasing post-ready remainder; retry does not refresh
it. No new helper, scheduler, dependency, UI action or configuration/public option.

Requirement trace:

- FEATURE-008 R1 requires primary Channels using normal native opt-in/consent
  and actual session/owner verification. Its R2 MCP child contract and bounded
  uncertainty/lifecycle requirements remain authoritative. Readiness is the
  existing normal initialized notification, not identity or enrollment proof.
- Existing DEFAULT timeout and finite startup handling motivate a bounded
  composition. Literal15 total across handshake plus publication is not a
  normative acceptance criterion; neither is30/45 introduced as one. Manager
  specifically proposed this finite allocation as a local implementation choice.
- Source counter964a9576 proves that readiness consumes the current publication
  budget, including ready14+metadata2 losing publication. It does not prove any
  hosted phase timing. Pinned SDK connects and sends initialized directly after
  initialize response; post-child consent delay remains unproved.45-second UI
  onboarding does not establish MCP-child startup latency.

Simpler alternative considered: let ready wait rely exclusively on consume's
current deadline. This lacks an overall startup bound because complete pre-ready
messages can refresh consume's deadline. Thus retain one finite aggregate ready
cap locally rather than remove the bound, add a framework or alter the parser.
Increasing the single shared15 to45 alone would still mix phase budgets and
does not demonstrate preservation of the original publication allowance.

[Candidate counter](check_claude_channel_budget_proposal.py) transforms ONLY an
in-memory copy of the project serve AST; product files remain unchanged. It
first reproduces all five original counters, then executes the proposed delta
with controlled clock/Ingress/capture/publication, denying any real Process or
HTTPServer construction. [Results](claude-channel-budget-proposal.json):

- ready14/publication2 succeeds at16; ready20/publication2 succeeds at22.
- ready31 refuses at30 with zero Ingress/capture/publication.
- ready29/publication16 refuses at44, publish0: retry does not reset the budget.
- cancellation before ready and EOF already stopped+ready both return without
  failure/Ingress construction. Missing initialized and existing consume behavior
  remain covered by the unchanged original counters and3 passing real-pipe/
  lifecycle tests recorded in964a9576.

Reproduce from works/:
`uv run --locked python ../probes/TASK-028/check_claude_channel_budget_proposal.py`.
The first experimental draft used copied function globals, so its intended
Ingress mock did not apply: it opened an ordinary loopback listener/read its
Python process identity, then was interrupted; context cleanup closed it. It
invoked no Native. The corrected candidate uses shared module globals, denies
real Process/HTTPServer calls, completes, and records zero such calls. No result
from the interrupted draft is counted as a pass or zero-query evidence.

Requested original reviewer disposition: assess this exact bounded local
allocation, requirement trace and stated30-cap limitation BEFORE product edits.
If selected, implement this small delta with meaningful real-main/serve/consume
regressions for delayed ready, no pre-ready capture, normal opt-in handshake,
missing initialize/initialized, EOF/cancel, publication deadline and existing
identity/cleanup/privacy behavior. Run relevant checks, then original coherent
source acceptance BEFORE manager may choose ONE actual validation. No runtime
selection, source implementation acceptance, new Native or actual-cause claim
is made by this proposal. TASK-028 WORK/TASK-016 held/cycle gated remain.
