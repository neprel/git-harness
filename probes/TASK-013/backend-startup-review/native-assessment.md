# Cold native evidence assessment

Reviewer/1. Evidencefbb2a39, product631e098, frozen capsule7ac6ccf6.
Verdict: qualified Linux ARM64 cold-history/same-SID Core resume evidence meets
this bounded CHANGE-007 component's stated oracle. No further native replay is
needed: the independently preflighted exact capsule executed successfully and
its raw records/source assertions agree. This is source/evidence review, not an
independent native replay or full TASK-013 acceptance. R1/R2 remain closed.

Independently verified all62 reported runtime hashes against exact Git source.
Archive/wheel/capsule identifiers agree with the frozen preflight. Driver reports
same pinned ARM image, networknone/no mounts, exit0 and successful container rm;
commands.json records actual create/start/inspect/exec/evidence-copy/rm exits0.
Native pin/hash/lock and audit foundation match the approved source. Positive
child loopback audit plus IPv4/IPv6/DNS denial controls passed. Native trace has
117 connect records and only127.0.0.1 IPv4 destinations. Fixed provider has3
requests, one explicit new turn,2 initial requests and no rejections; the controller
asserts zero provider delta throughout cold infrastructure operations.

Raw command log contains exactly one native import, official standalone export
for the imported SID and saved SID, then foreground --session with the original
saved SID. Import-attempt record agrees. Separate import/preview/recover processes
return5/5/0; recovery result is direction recover, added0 and SAME candidate SID.
Frozen controller asserts unchanged pending receipt/source bytes and no repeated
import, preserved candidate/checkpoint context and no helper/managed service left.
The synthetic source is limited to this writer/recovery proof, not a native
cross-harness migration claim.

cases.jsonl records initial native PID68 and resumed PID317 at the same actual
nested launch directory, both routed to the same saved SID. Initial transcript
contains old context/fixed reply; resumed transcript contains old context, the
explicit new turn and fixed reply. Controller stdout equals controller.json and
report.controller. Source assertions verify old/new native and canonical prefixes,
exactly+2 events, fresh labels/tokens, old activation UNKNOWN, ordinary foreground
replacement service, both TUI exits0, stop0 and no forced TUI kill. Strict preview
asserts identical owned files/mtimes/proofs/index and no native command/process;
profile mismatch refuses before helper or alternate DB creation. These are bounded
assertions of the executed immutable oracle, not inferred from a passing summary.

README/history changes retain Linux-only qualification, generic cold failures as
uncertain, strict previews and no full-route/macOS claim. One maintained document
still needs a small correction before final task closure: works/docs/configuration.md
says startup without a matching backend is unfinished and probe/read/preview never
start a service. Update it to the approved distinction between actual bounded
temporary native CLI history IO and non-starting probe/send/strict preview. No
product-code correction or additional native run is indicated by that stale text.

All reviewer evidence checks ended; no native execution/container/provider by
reviewer. Native resource is clear. Owner LICENSE/AGENTS, original evidence and
peer changes preserved. No task move/current-spec sync/archive performed here.
