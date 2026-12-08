# Read-only scope for the pending owner amendment

Planning only. Owner-final amendment approval and a subsequent manager assignment
are still required; no policy implementation is part of source63f000c1.

Keep adapter-specific changes at actual Native input boundaries. Distinguish
Native DTO/history records from Git Harness-owned receipts, registration proofs,
challenge/enrollment messages and canonical indexes: a broad search-and-replace of
exact-key checks would wrongly weaken internal contracts. Preserve those internal
formats and actual owner/PID/birth/cwd/home/recipient/prefix/cursor protections.

Concrete first touchpoints to inspect under an approved assignment:

- OpenCode api.py `_data` currently rejects additional envelope keys even when
  required data exists. Classify unused Native response metadata independently of
  the required data/body, endpoint and actual peer identity. Essential target/session
  data cannot be invented from another response or cached session.
- Existing Codex/Claude/OpenCode/Pi history decoders already have loss counters
  for some unsupported metadata/wrappers. Reuse those existing paths to retain
  known content and surface optional metadata drift. Unknown message/event data
  that prevents faithful required history is a command error, not permission to
  silently drop conversation content. Determine essentialness per operation.
- Antigravity Native selection/history metadata needs separate classification
  from controlled writer/receipt structures. The task probe's exact-preview
  comparison is not a product parser defect and must not drive policy changes.
- Pi protocol/native, Claude channel and OpenCode witness strict-key checks often
  describe Git Harness-owned transport/proofs rather than arbitrary Native
  metadata. Keep their integrity checks unless an exact approved Native boundary
  demonstrates that a field is nonessential; no generic parser relaxation.

Use existing visible warning paths: command config prints ConfigureResult.warnings;
run/sync pass warning callbacks that print `warning:` to stderr; sync exposes
existing source/projection loss counters in normal/JSON output. A counter alone
must not be assumed to satisfy a visible-warning requirement for every command.
Connect actual adapter observations to these paths with the smallest local change;
do not add a logger/configuration/transport framework or dependency.

For indispensable missing/malformed inputs, use the existing command error path
with a clear adapter/operation/required-field explanation. The invoked command
fails; the native session, unrelated workers and triggers remain alive. Never
claim delivery/success, switch recipient, guess an ID, stop the native session or
reset history because an optional field changed.

Affected ordinary tests should demonstrate: extra/missing optional Native metadata
warns and preserves useful result/content; indispensable data errors only the
requested operation; no fabricated success/recipient or missing history; existing
owner/prefix/no-op/uncertainty guards and unaffected workers survive. Reuse current
adapter mocks/CLI output tests. Any needed native verification is separately
coordinated after exact approved source review, not inferred from this plan.
