# TASK-027 private v2 correction review

Reviewer/1: RETURN productc3c6a4c/evidence3b20260 for one ordinary compatibility
defect. Whole task remains open independently for material legacy-channel scope.
[Artifacts](v2-repair-artifacts.json):95Git/wheel/sdist bytes match source; new
wheel042e0730. Independent128focused codec/Core/End/fullgraph tests pass in1.52s;
fullRuff and format251 pass. No product edits or Native/model execution.

## P1 — saved v2 prefix is still interpreted with v3 candidate selection

The new selected-channel check correctly avoids a blanket current off-graph ban,
and retaining outputv2 fixes the previous common-format conflict. However
previous=_all(prefix) still uses the new channel-aware candidate predicate.
A valid old v2 checkpoint can contain ordinaryUSER+assistant, followed by an
unselected isMeta channel USER as another root, with no last-prompt yet. The
actual prior837reader ignores that meta candidate and records ordinaryassistant
branch_head while retaining all three physical rows. Native later appends only
last-prompt selecting the same ordinaryassistant: no selectedchannel or changed
portable events. Oldreader continues normally, but newdecoder reconstructs the
saved three-row prefix as channel-root branch and raises activebranchchanged.

[Independent decoder counterexample](v2-prefix-selection-counterexample.json)
uses both actual source revisions. [RealCore regression/control](test_v2_prefix_selection.py)
creates the checkpoint through the real prior decoder, then advances Native
metadata with exact prefix unchanged. From frozen c3c6a4c works:
uv run --locked pytest /absolute/probes/TASK-027/observation-review/test_v2_prefix_selection.py --no-cov -o addopts='' -q --tb=short
Result1legacycontrolpassed/1currentfailed in0.69s; actualCore reports
Claude active branch changed or rewound at history.py466. Initial standalone
setup used git after the test fixture clears PATH and failed before verification;
using the pre-fixture discovered absoluteGit fixed that setup, not product code.
The source/data graph is synthetic validNative format, not a newNative claim.

Minimum correction: validate the savedv2 prefix using its v2 conversation/leaf
selection semantics, preserving the exact old branch/provenance interpretation.
Keep current selectedchannel refusal and all physical-prefix/branch/commonformat
guards intact; do not skip the comparison or invent lineage. Propagate any
private selection mode through recursive stable-prefix decoding. Add the actual
Core off-graph-beforecheckpoint/later-explicitleaf regression alongside existing
ordinary continuation/newactivechannel refusal/freshv3 tests. No common API,
hidden marker, new store or Native replay is needed.

Other source findings stand: scoped legacy outputv2, activechannel conflict before
publication, documented compatibility boundary, freshv3 code path unchanged.
No acceptance of this private component until the concrete ordinary case passes.
Owner/manager compatibility reconciliation remains separate from fixing this bug.
