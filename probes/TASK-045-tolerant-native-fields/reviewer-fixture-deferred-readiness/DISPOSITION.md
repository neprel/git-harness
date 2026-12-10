# Read-only contract disposition: fixture orchestration after exact pre-paste deferral

Conclusion: NO CONTRACT BLOCKER for a narrowly scoped positive ordinary/imported
TEST caller to reuse existing readiness wait and explicitly invoke message again
after ONLY the exact known pre-paste deferred3 result. No implementation accepted
or product retry behavior authorized by reviewer; exact delta/control review needed.

Approved FEATURE-003R3 defines product deferred3 with reason, forbids infinite
retries/automatic resume and unsafe terminal input. R4 forbids retry after possible
paste/submission uncertainty5. Product deliver() makes one attempt and returns;
it falls back to tmux only after definite native non-delivery. Keeping that code
unchanged while a controlled test actor awaits its required precondition is not
adding a product automatic-resend/resume facility. Existing test lifecycle wait
must contain orchestration; do not add a new loop, deadline, retry service or
general message retry API. No inferred permission from cached readiness.

Source proof: exact unique fixed reason 'pane or input state changed' occurs in
TmuxTransport.send AFTER owned load-buffer but BEFORE attempted=True, paste-buffer
and Enter. Finally deletes the temporary owned buffer. Therefore this exact
deferred result identifies the no-paste branch; loading that buffer is not TUI
input. Actual Linux483670 JSON reports this exactstatus/transport/reason3, but
does not identify which safe() predicate changed. safe() combines current captured
descriptor/owner/enrollment verification, fresh adapter idle/safe-terminal proof
and pane/foreground identity. No metadata, rendering, owner-death or clock cause
can be inferred. Post-paste uncertainty uses different fixed reason/status5 and
MUST NEVER be retried, regardless of later apparent empty prompt.

Minimal scope for a proposed implementation:

- Only positive ordinary/imported fixture message call sites. Leave product
  TmuxTransport/deliver/CLI, negative busy-message expectations, Channels Main and
  history/canonical assertions unchanged. Do not change global cli expected-code
  behavior for arbitrary commands or suppress its failures generally.
- Capture original verified runtime AND descriptor before this original message
  operation. Before every further attempt revalidate SAME identity and fresh
  required readiness; unknown/new owner/SID/descriptor must not be adopted. Verify
  original context after observations/results too. Product itself still performs
  all capture/lock/rechecks for each invocation. No cached probe grants authority.
- Code0 accepted completes this ONE logical message operation. Only positively
  recognized exactcode3/deferred/tmux/fixedreason permits returning not-ready to
  the EXISTING wait. Do not use substring/code3 alone. Malformed/mixed/other-error
  output and any other result must preserve immediate failure.
- Uncertain5, including postpaste/Enter/ownership uncertainty, is terminal for
  the fixture operation: no retry, no native fallback, no clear/replay or invented
  nonadmission. Otherdeferred/unavailable3 reasons do not gain retry permission.
- Preserve existing readiness/dead-pane/identity/mock/final-helper/lifecycle
  conditions, message text, negative busy result, fixed Main counts, expected
  single user/reply histories, sealed prefixes and cleanup. No new time value,
  grace, input while unknown, synthetic empty frame or public runtime behavior.

Required focused controls: exact pre-paste3 followed by fresh same-runtime
readiness then accepted0 produces only one actual paste/Enter/accepted message;
differentreason/transport/status, malformed/errors and uncertainty5 terminate
without another invocation. Owner/descriptor/SID replacement between attempts
prevents further calls; stale previous ready does not suffice. Existing negative
busy and canonical/no-duplicate message oracles remain. No Native/CI rerun for
this read-only disposition; real historical changed predicate remains unproved.

Evidence: source-verification.json, original483670 linux-first-failure.json and
official Linux joblog. No source/index/Native/CI/actor-message retry action.
