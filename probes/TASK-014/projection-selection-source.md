# Projection and approved probe-selection source checkpoint

No native Pi/real SDK/model execution or public capability promotion. TASK-025
is independently accepted at37beb40, manager record9f05239. TASK-014 remains active.

Owner-approved CHANGE-0099fafb41 adds only the trailing optional ProbeRequest
registration_path and generic selected-Target forwarding at all known Core probe
sites. Internal OpenCode read has no Core Target and retains None. Four real Core
tests exercise old third-positional expected_input/equality/asdict, unchanged
WriteHistoryRequest, actual predecessor/session/launch/import/delivery/worker
forwarding, two custom files and canonical aliases. No Pi branch in common code,
new CLI/environment/descriptor field or common history schema is added.

Private Pi materialization exclusively publishes fresh native JSONL and places
its prefix hash/extent, explicit import leaf and canonical projection receipt in
existing opaque history_context. No sidecar/backend/store is introduced. Existing
pending/checkpoint records retain this context. Native registration reads its
exact selected canonical history and preserves the matching import context.
Prefix changes and ownerless native extensions refuse; no live file-tail leaf.
Read-only sealed projection bytes can also be read after positive known-owner
process death. This does not attest replacement inactivity; probe remains separate.

Core composition exposed a previously uncounted timestamp transformation: Pi's
millisecond integer decodes Z/offset/extra-zero ISO spellings into .000Z even
without precision loss. Before-fix common import failed exact payload readback
with no loss reported. Serializer now counts pi.timestamp_format_normalized for
this case, with three spelling regressions; native JSONL format is unchanged.
Model/usage metadata additions and precision loss retain their existing counters.

The shared-parent association gap is not solved by checkpoint equality. Draft
now requires an existing exact requested-SID owner proof for ownerless fallback;
missing/foreign/sibling selectors stay unknown. A fresh publication therefore
stays pending until a sufficient exact file association is available. Source tests
prove repeat does not republish and, with actual Core registration of a synthetic
known writer followed by its positive process exit, recover the same candidate.
Live B is active even after file extension; retired same/different-SID live
backends remain unknown. Controlled source processes positively exit before
cross-harness fixture registration, preserving actual Core replacement guards.
No new native process is used; these are ordinary owned Python test children.

Manager/reviewer are assessing the remaining gap described in
shared-history-selection.md. A possible extension to CHANGE-009 is not yet
authorized. No WriteHistoryRequest selector/persistent target/scan was added.

From works/:

```
uv run --locked pytest -q --no-cov tests/unit/test_pi_*.py tests/integration/test_probe_selection.py tests/integration/test_pi_import_selection.py
```

199 focused checks pass in projection-all-focused.log; source Ruff passes. Earlier
failed logs remain: uncounted ISO normalization, missing known predecessor handoff
in fixtures, checkpoint-only foreign-selector false result, expected loss/type
assertions. Qualified corrected results: storage-focused-r1.log,
import-selection-focused-r2.log and projection-forwarding-focused.log.
Full portable/package gates are still required for this new checkpoint, together
with owner-requested1.0.0 metadata at the next packaging boundary. No native scope.
