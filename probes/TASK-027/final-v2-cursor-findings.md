# Final audit: reader-only graph-v2 compatibility is not Core compatibility

Confirmed real Core/HistoryStore counterexample against product9e87771 (runtime
7bbc4be, codec6943df3). No Native invocation or product change in this audit.
`test_final_v2_cursor.py` builds an ordinary no-isMeta old-prefix case, records a
real canonical checkpoint with the prior v2 cursor identifier, then restores the
current reader. The reader accepts the old physical/graph prefix and returnsv3,
but real Core checkpoint publication rejects: "native cursor was rewound,
replaced or changed lineage". Existing canonical snapshot/Native bytes remain
unchanged. One test passes by asserting that counterexample; initial missing
standalone-fixture collection failure is retained separately.

Source: works/src/git_harness/history.py record_checkpoint forbids format_version
changes even after exact validated_from. The private Claude decoder's apparent
ordinary-v2 upgrade and new-channel append tests exercise decoder output only;
they do not establish whole-Core compatibility. Current docs claiming an old
ordinary prefix can advance to v3 are too broad. New v3 native r8 actual proof is
unaffected; no data is rewritten and no Native replay is indicated.

Report to manager/original reviewer before further code. No common guard/API/
format identity relaxation is authorized by this finding. Minimum Claude-only
option: preserve v2 output for truly unaffected ordinary v2 streams, but refuse
any new recognized channel row on that legacy checkpoint rather than invent a
v3 upgrade or rewrite committed history. Fresh v3 streams retain actual verified
channel behavior. Such a boundary must be explicitly coordinated/documented and
covered through real Core, not just decoder tests. A transparent v2->v3 upgrade
would require a coordinated common lineage decision and is not inferred here.

Reproduce from works/:
uv run pytest -q -c /dev/null ../probes/TASK-027/test_final_v2_cursor.py
Only Python/fake Native facts/real Core store are used. TASK027 remains assigned
and incomplete; full final submission waits for this source boundary decision.

## Existing-interface information boundary

ReadHistoryRequest provides session/timeout/cursor/dry-run, not the saved
canonical prefix. NativeCursor has only harness/SID/format/count/hash/byteoffset/
lastUUID/branchhead. For a fixed Native graph whose channel USER is on the
assistant path, the old v2 reader's omitted-USER result and a hypothetical new
v2 reader's included-USER result have identical cursor fields and Native bytes.
Their canonical content differs. Thus appending a channel event while retaining
an indistinguishable v2 cursor cannot safely establish later old-prefix checks
without additional state/proof; target/canonical lookup hacks are not inferred.

Refined private candidate: retain the exact v2 format for no-op/ordinary appends
on validated unchanged legacy streams. Refuse recognized ACTIVE channel history
before any canonical append, keeping strict existing prefix/branch checks. An
inactive unrelated off-graph channel-shaped metadata row need not cause blanket
refusal if the exact legacy graph/physical prefix remains valid. Fresh v3 streams
remain unchanged. Manager/original assessment is required before this candidate
becomes implementation; no blanket restriction is introduced for convenience.
