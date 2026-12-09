# TASK-045 independent fixture transport disposition

Reviewer reviewer/1, manager-requested pure-data/source review while sole hosted
watch48191838550 remains active. Exact current channel_controller.py SHA256
8e68811dd7f1711af7acaf15ff8ab28f88f59e438717253103f842c96e792205 matches
ec583942/94ab39ff candidate. No product/source patch or Native client execution.

Verdict: CONFIRMED independent general fixture DSR correctness defect. Recommend
narrow correction of existing View.pump terminal-response ordering, preserving
existing Renderer/oracles/warnings/Native input contract. This does NOT prove
historical local or current hosted cause. Manager owns candidate/cancel decision;
reviewer has not cancelled/retried anything or inferred failure from duration.

## Independent reproduction

Loaded unchanged developer test_dsr_source_control.py (hash in verification.json)
and invoked its ONE actual View.pump/existing Renderer control. Only probe OUT
was redirected to reviewer-owned directory, preserving original evidence files.
No fake terminal parser, Native __init__, waitpid child, delay or new timeout.
Actual Renderer uses existing private cat-only tmux; finally closes owned socket/
renderer. Independent result FAIL with EXACT same input/reply/frame bytes as
original: clear/home+AB ->6n ->CUP10,20+Z in one actual read. At query row1col3,
expected ESC[1;3R. Actual reply ESC[10;21R equals post-chunk row10col21. Recorded
original calls feed(wholechunk) then cursor(20,9), exactly one answered query.
This is terminal request/response ordering, not a whole-schema preference.

## Smallest justified correction

Correct the already-existing terminal responder so each6n is answered for the
position AT that request, before later stream movement is used as its answer.
Preserve raw output order, query/reply count and ordinary Native bytes. Keep
existing Renderer; do not add an emulator/framework or loosen empty-input,
permission, cursor, foreground or model checks. Chunk segmentation/multiple
queries must not change the semantic answer; a simple split that still races
existing FIFO delivery is not validated merely because its code looks ordered.
Use the same actual control and focused ordinary segmentation/order checks to
verify concrete implementation. Renderer-generated in-order replies, if usable
through its existing terminal channel, are an implementation option rather than
an assumed proven capability of an untested new interface. No arbitrary sleeps,
new deadline, or new Native query/input is justified.

This is a source-correct fixture repair in its own right. It should not be
advertised as the known cause of frame241ad11e: original View.output/DSR count/
interleaving was not exported. Zero hits in saved rendered/native files is NOT
zero actual queries. Actual Native buffer and hosted phase/cause remain unproved.
Prior independent local predicateFalse/onlyprompt_emptyFalse assessment stands.

## Existing Core stderr capture versus transport fix

_core_launch_capture/_CORE_STDERR_ENTRY already redirects Python's sys.stderr
object to an exclusive0600 phase file, preserving Core argv tail/normal exits/
stdout; existing help/error tests cover those semantics. It does NOT dup2 fd2.
Core Popen inherits fd2 normally, so Native stderr/TTY is not redirected by that
Python-object-only scope. This is a legitimate EXISTING fixture-channel separation
candidate when independently required to distinguish Core diagnostics from Native
UI, provided actual Core warning/error contents remain retained and checked.
It is not warning suppression or a new logger by itself.

But it does NOT fix the proven DSR responder defect. Do not adopt it merely to
make this case green or claim it proves ordinary unmodified shared-TTY product
behavior. It removes a class of Core output from the observed surface and thus
narrows that particular display-path coverage. There is no proof yet of a product
command failure versus stale rendered residue; preserve that limitation. Do not
strip warning-looking prompt rows, invent actualbuffer emptiness or suppress
approved drift warnings. No stderr patch is approved/implemented by this review.

Recommendation: address the confirmed minimal transport correctness issue first;
assess an exact capture-only proposal separately only for its explicit channel/
evidence objective. This disposition does not authorize an additional Native
attempt or a new CI run; manager coordinates further exact artifact work.

No reviewer source/index/fulltests/Native/owner-state action. One independent
ordinary source control, original red evidence unchanged, pure-data output retained.
Standard ghwatch remains ACTIVE with no actual new failedjob/step at this report.
