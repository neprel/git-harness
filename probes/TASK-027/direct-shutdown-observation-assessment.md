# Direct shutdown: minimum next observation — reviewer/1

Source-only assessment at accepted837f819. Existing hooks.handle validates
SessionStart/SessionEnd then deliberately performs no registration/cleanup;
original-receipt finalization belongs to owned supervisor only. channel_server
closes its ingress on transport exit and holds no paired native SessionEnd route.
Therefore ordinary direct mode has NO implemented automatic receipt cleanup.
Normal native exit or a disappeared endpoint cannot be reported as that feature.

Independent unstarted pinned inspection is recorded in reviewer-shutdown-* and
reviewer-mcp-stop-* reports (nativeinvocations0, removed containers). Pinned SDK
close routines include stdin end and bounded signal fallback. These routines do
not establish the outer interactive SessionEnd-to-MCP teardown ordering or give
a hook access to the child's original receipt. Current public docs also describe
signal-driven disconnects; do not transplant newer-version timings into2.1.295.
No source evidence here justifies guessing a live endpoint during SessionEnd.

Recommend ONE finite observational native case after exact reviewed preflight
and separate manager scope, not a full lifecycle acceptance attempt:

- One ordinary explicitly opted-in interactive TUI, current pinned Linux Docker,
  current installed package/managed MCP, normal consent/trust/API-key dialogs,
  fresh private profile, approved local verified-TLS bootstrap/model mocks.
- One idle common Core channel message with literal Unicode/newline/slash/sender
  envelope, at mostONE channel-triggered fixed MAIN response. Budget any already
  source-known native housekeeping separately; unexpected requests fail. Hold
  that MAIN to observe the source's current busy refusal/no-write without a
  second model response. This does NOT establish actual busy queue admission.
- Save actual native request/context, persisted transcript and a read-only/Core
  export comparison, including actual isMeta/role/content. No guessed codec fix.
- Observe normal exit and content-free native SessionEnd-hook start/end, MCP
  EOF/signals/child termination and parent exit using fixture/audit evidence.
  Do not add a production receipt store or make test timing logs authority.
  Source-supported pairing can be designed after real ordering is known.

Zero workers is sufficient initially: adding a timer solely to rediscover the
known missing direct finalizer is unnecessary. If manager later requires one
worker observation, bound it explicitly and label manual stop as fixture cleanup,
never a normal-finalizer pass. On all paths export partial evidence and terminate
only known owned fixture processes/container within existing budgets. A successful
delivery/serialization observation still leaves automatic direct cleanup open;
failed setup/eligibility remains failed, with no automatic retry.

This targets unresolved facts without repeating012 fallback or accepted history
scenarios, adding a daemon/store, or enabling optional Core-run flags. Known
unimplemented cleanup must remain explicit even if manual Core sync/stop succeeds.
Before execution, require concrete exact wheel/scripts/input hashes, bounded
request/bootstrap matrix, meaningful source/fake checks and original-reviewer
preflight. No native/model execution is authorized by this recommendation.
