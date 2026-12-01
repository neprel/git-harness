# TASK-026 corrected menu selection returned current state, not rewind

42020cd6ed67d5a5fe5546066749bd6a0ac4f09f /656-input8c5110b5 case has controller/
capsule/driver0 and normal direct Native73 EOF0/nonforced. That alone is NOT
actual rewind acceptance: the private oracle selected the DEFAULT menu item
without verifying which item was selected. Preserve raw exit0 and incomplete
oracle semantics, do not relabel them as a failed process or completed rewind.

Native73/birth1796111432.92/originalSIDc71d3d46-2cb1-482e-9b1e-52e2bdd4e7bc
remains sameID/gen58b917ec0dbb4bd69b1d35c5287410f2 after menu closes. Current
native-backed probe/check0 says idle/safe_queueTrue/terminalFalse; public sync0
preserves original descriptor/canonical2. No public message/second Main/worker.
Original reply remains visible, empty composer/no prefill. Coherent original/final
history snapshot SHA/tables/rows/codec are EQUAL; only source-file SHA changes.
No actual history cut, context rewind or new Native turn is established.

Actual captured menu indices are now retained: original history seed row8,
Rewind header15, menu seed17, Keyboard Enter Select hint22. Header-to-hint scoped
oracle correctly excludes underlying history, but scope alone does not prove
selection. Private menu Enter was sent with NO navigation or selection readback.

Data-only pinned source resolves this: RewindModel.populate at0xabc6bc0 reads
item count, subtracts1 and stores selected index at+0x28. It appends the static
80-byte item0xb5d91c0: first word-1, label (current) (verified relocations/string
span in rewind-ui-source.json). RewindModel.Update Enter at0xabc7c8c branches on
index-1 to a closure that returns the SAME native message as Escape. The bounded
rewind-populate.asm/rewind-update.asm/rewind-close-closures.asm and View are retained.
Thus default-current selection closes the menu, consistent with observed no-change
facts. It is not a product rewind failure or evidence of same-ID ACTUAL rewind.

Actual initial fixed Main42020B/SHAe4906f9f103d38a3eed41a792417d440d2a35fc951a4027ce4421d14d03a79b1,
one known847Btitle/reject0. Eight unchanged raw files in rewind-scoped-native-result,
complete236517-byte audit/export0/remove0/actualabsence10.134032s. Container
b4bb39f1df849d056f64f08dd0c7ad12728d6d5c122ec09564af959ac4c4c5d9 removed.
First menu-open failure6f2644ca/d72bb24c remains unchanged separately.

Necessary private correction: source-verified default-last (current), one own
prompt before it, actual visible Up navigation; one Up selects that prompt.
Require fresh actual selected-row style readback (prompt/current highlights
change under same visible menu) BEFORE one Enter. Preserve actual menu body and
before/after public row styles. No blind default selection/product guard changes,
extra UI variants, repeated accepted components or unchanged replay. Reach actual
rewind outcome once, report real effects, then bounded compaction/final suite.
