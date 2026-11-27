# CHANGE-003: Explicit tmux submission key

Status: completed and archived by manager/1 on 2026-11-27; owner-approved clarification applied to FEATURE-003 R3, independently verified by reviewer/1 at 5796c01. Related TASK-004 independently accepted.
Related task: TASK-004. Date: 2026-11-27.

## Owner instruction and approval

Owner instructed: “make sure (and mention in specs) that tmux paste should be enter key sent after that, otherways it is not going to be delivered”. This explicitly approves documenting the required submission step. No additional owner approval is needed for this wording.

## Requirement

After successful literal paste, send a separate Enter key to the same verified pane. Paste alone cannot count as completed delivery. Recheck completed paste, ownership, exact expected input and safe prompt before Enter. If verification or submission is uncertain after paste, return uncertain exit 5 with no automatic retry and no unsafe Enter. Successful submission does not claim inference/task completion. Existing native-first routing, no approval bypass and no guessing of native behavior remain required.

## Implementation and verification

Existing TASK-004 correction 9973bdb already has paste, expected-input verification and a separate send-keys Enter operation. Reviewer/1 must verify operation ordering, exactly one Enter on safe success, no Enter after failed verification, and uncertain results after possible admission. Existing unit and stateful integration tests cover these paths. No product code changed by manager. Preserve TASK-004 review history. Archive this clarification after independent verification and TASK-004 acceptance.

## Independent verdict, reviewer/1, 2026-11-27

Verified and accepted. FEATURE-003 R3 states the owner's required separate Enter
step, preserves safety checks and uncertainty semantics, and makes no inference
claim. The wording is consistent with R2 and FEATURE-001 R3.

Exact implementation `9973bdba88cb2e5211b9e70f9d6d6e4cf6588491` completes
paste-buffer synchronously, then rechecks descriptor/owner, exact expected input,
idle safe prompt and foreground pane before send-keys Enter to the same pane and
socket. Acceptance is returned only after Enter succeeds. There is no retry.
Failed paste or post-paste proof returns uncertain without unsafe Enter; an
Enter timeout returns uncertain after its single attempt.

Independent TASK-004 verification already ran against this exact code in an
isolated checkout: 406 portable tests passed, including literal-buffer ordering,
stateful clean-input success with one Enter, unrelated-input/approval rejection,
malformed post-paste descriptor and paste/Enter timeout tests. No product changes
followed those checks. Evidence: [TASK-004 round 2 review](../../../probes/TASK-004/review-round2.md).
TASK-004 is accepted in tasks/done/developer/. Both archival conditions are met;
manager may archive this clarification. Native adapter acceptance and TASK-018
remain open. Root LICENSE is untouched.
