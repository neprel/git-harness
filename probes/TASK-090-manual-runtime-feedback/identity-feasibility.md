# Stable public identity: bounded source feasibility

Developer/1 read-only addition requested by manager after the Pi investigation.
No code, public descriptor, private proof, worker record or process was changed.
No native client or subprocess was executed. This is an implementation-scope
warning and minimum design direction, not approval or a completed migration.

## Existing separation is incomplete

- `session.RuntimeOwner` has public `agent_id`, PID/birth `process`, and
  `runtime_id` with `compare=False` (`session.py:40–44`). Independent pure-Python
  control confirms owners with identical public ID/process but different
  `runtime_id` compare equal. No PID was looked up or signalled.
- Native `runtime_id` cannot simply become the generation: Pi/Codex construct it
  from the native SID, OpenCode may leave it empty, and same-process A→B→A can
  return to the same native SID. Boot/PID/birth still identify the same process.
  Making `runtime_id` comparable alone does not close that ABA boundary.
- `_prepare_registration:851–955` preserves the public label only for the same
  live process/harness/SID and otherwise mints another label. Registration's
  retired-owner path also mints a label for verified same-SID return. This label
  currently supplies an ownership epoch; just retaining it removes that epoch.

## Concrete consumers to preserve

1. `session.py:797–817`: retire/stop captured old workers currently depends on
   `data["agent_id"] != previous["agent_id"]`. Stable labels would skip cleanup
   unless this condition becomes a verified private-generation transition.
2. `local_state.py:194–205,256–269,270–365`: pending candidate filtering, binding
   refresh, launch receipt invalidation and retained previous bindings key off
   agent labels. Stable labels must not hide/filter all generations or discard
   a still-needed predecessor profile locator.
3. `processes.py:148–160,224,294,614,846–875`: worker fingerprints and live-owner
   comparisons exclude native runtime identity, while original-owner stopping
   selects records by public label. A late predecessor callback must neither
   adopt a successor worker nor stop it. Exact worker PID/birth/argv/boot checks
   remain necessary, but do not identify which owner generation created it.
4. Native captured receipts must retain a generation, including Pi's strict
   `registration.original_receipt:141–175`. Old callback replays cannot be
   upgraded merely because the public label and native SID are equal.
5. `_proofs` uses a digest of public registration excluding only saved triggers
   (`session.py:420–456`). Two successive generations can have byte-identical
   descriptors after stable identity. Existing public descriptor mismatch is
   therefore not a sufficient pending/publication commit marker in that case.

## Minimum feasible direction

Keep logical `agent_id` in the existing public descriptor. Add one private owner
**generation** to the existing local ownership proof/receipt, not a public field,
new registry or separate service. Generate it on a proven runtime transition;
reuse it for an idempotent repeat of that same admitted runtime. Retain native
`runtime_id` as its existing adapter evidence rather than silently repurposing it.

Capture and compare generation in current-owner/retired-owner checks, worker
association/fingerprint/private worker proof, trigger restoration and original
cleanup receipts. Keep boot/PID/birth, target, harness/SID/profile and native
association checks conjunctive. The public worker/check presentation need not
expose the new private value. A copied public descriptor is still provenance,
not local runtime authority; a fresh receiving runtime obtains its own generation.

Reuse the current atomic `owners.json` publication mechanism, but explicitly
handle a byte-identical public descriptor: its private generation commit must be
unambiguous at the atomic local-record replacement, not inferred from an agent-ID
change or a public-file timestamp. For changed descriptors preserve the existing
current/previous pair recovery and write ordering. Reconcile pending/launch
receipts and original-source bindings by generation rather than logical label.
This needs owning crash/interruption controls before being treated as solved.

Migration must preserve existing descriptors/history. A legacy receipt lacking a
generation cannot authorize a different newly admitted generation through a
label-only fallback. Define safe legacy same-runtime adoption or explicit
uncertainty/reconfiguration, with actionable recovery; do not manufacture proof
for a stale callback. This compatibility boundary is a plan requirement, not an
instruction to invalidate all installed integrations immediately.

## Minimum verification additions

- Same logical ID across ordinary restart, harness switch, native SID change and
  verified same-process A→B→A; generation changes only at true transitions.
- Idempotent repeated callback retains generation and does not restart workers.
- Stale callback/stop/finalizer from A1 cannot publish into, adopt workers from,
  erase bindings of, or stop A2, even when PID/birth/SID/endpoints match again.
- Old workers end on handoff; successor workers survive predecessor cleanup;
  saved definitions remain while runtime associations change.
- Native receipt replay, imported/copied descriptor, reboot/PID reuse, unknown
  proof, legacy upgrade and failed publication remain fail-closed.
- Interrupted two-file publication and unchanged-public-bytes publication select
  exactly one committed generation and preserve prior canonical history/locators.

This crosses existing Core ownership, worker association, publication recovery and
adapter receipt boundaries. It is not a one-line public-label fix. Manager owns
contract reconciliation and the future bounded implementation estimate.
