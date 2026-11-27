# AS-SPEC-003: Explicit tmux submission key

Status: owner-approved clarification applied to FEATURE-003 R3; independent verification pending.
Related task: AS-004. Date: 2026-11-27.

## Owner instruction and approval

Owner instructed: “make sure (and mention in specs) that tmux paste should be enter key sent after that, otherways it is not going to be delivered”. This explicitly approves documenting the required submission step. No additional owner approval is needed for this wording.

## Requirement

After successful literal paste, send a separate Enter key to the same verified pane. Paste alone cannot count as completed delivery. Recheck completed paste, ownership, exact expected input and safe prompt before Enter. If verification or submission is uncertain after paste, return uncertain exit 5 with no automatic retry and no unsafe Enter. Successful submission does not claim inference/task completion. Existing native-first routing, no approval bypass and no guessing of native behavior remain required.

## Implementation and verification

Existing AS-004 correction 9973bdb already has paste, expected-input verification and a separate send-keys Enter operation. Reviewer/1 must verify operation ordering, exactly one Enter on safe success, no Enter after failed verification, and uncertain results after possible admission. Existing unit and stateful integration tests cover these paths. No product code changed by manager. Preserve AS-004 review history. Archive this clarification after independent verification and AS-004 acceptance.
