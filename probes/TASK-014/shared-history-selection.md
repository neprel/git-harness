# Exact selector association: shared history layout

Source/fake finding during approved CHANGE-009 implementation, not native proof.
The four generic forwarding/constructor tests pass; no common policy is changed.

HistoryStore.root is Target.path.parent/history. Consequently /cwd/one.json and
/cwd/two.json share index/pending/checkpoints even though their descriptor and
owner-proof paths are distinct. A path-only match of ownerless B's opaque import
context against a checkpoint/pending record is insufficient by itself.

Actual failing test in import-selection-focused-r1.log: B is materialized through
real Core under /cwd/exact.json. Probe(B, registration_path=/cwd/unrelated.json)
incorrectly returns False although unrelated.json is absent. This must become
unknown. No passing/native claim is made for the draft activity implementation.

A selected descriptor and exact target-bound native-context proof can anchor
the canonical source, or Pi's own current/retained B owner. But an additional
question remains for two existing custom files that share the same canonical
source: if B later registers under one file, the other file sees B's checkpoint
but does not see the first file's known owner proof. No target name is recorded
in the canonical pending/checkpoint itself. WriteHistoryRequest does not carry
one. We will not add a selector store, directory scan or persistent target to
an opaque import receipt without an approved concrete solution.

Manager/reviewer should assess the minimum association using existing records.
Until then unrelated/missing/ambiguous selections must remain unknown. Exact
owned B proof remains sufficient to report its positive live writer; no false
absence may follow merely from a sealed prefix or a path supplied by a caller.
