# TASK-027 r8 qualified actual verification

Reviewer/1 independently verifies original r8 bundle, accepted6943df3/wheel6d642156
and exactecd2454/manifestd32da32f preflight. [Offline verifier](analyze_r8.py),
[checks/hash inventory](r8-verification.json). ReviewerNative/model0; original
bundle untouched. Result: QUALIFIED FUNCTIONAL PASS for actual corrected history
and direct End. Original capsule/driver result remains FAILED, not rewritten.
No whole-task/capability/release acceptance or Native replay authorization.

## Original analyzer failure

Controller completed0, Nativeexit0, no forcedcleanup; export0/container rm0.
Capsule then raised min(empty), driverexit1. The frozen lifecycle parser searches
literal exit_group(0), but parent61 has an authentic unfinished/resumed syscall:
exit_group(0 <unfinished...>, then <...exit_group resumed>)=?. Joining by PID/name
reveals the same zero-exit argument. Native status0 independently corroborates it.
This is an offline parser defect, not a product/history/worker failure. Both facts
remain recorded. No fresh TUI/model run is needed solely to repair that parser.

## Actual graph and automatic history

After-exit artifact contains22actual indexed rows. Last-prompt leaf at row13
selects row12; following actual UUID/parents produces indices5,6,7,8,9,10,11,12.
USER5/isMeta:true is the exact controlled channel envelope. Four real attachment
parents6..9 connect it to assistant10; no ancestry stitching/reducedfixture is
used for this acceptance. Canonical provenance UUID/record indices5/10 match the
actual captured rows and literal text. This closes P1 for this real native graph.
Other native metadata and pending command-tail rows remain excluded by the normal
branch rules; no claim that all Native USER-type rows become portable text.

The earliest held graph captured3metadata rows before the asynchronous USER append;
actual baselineCore sync then captured USER1 with cursor10/32088bytes. Reply graph
has17rows including actual USER+assistant; canonical before-exit still exactly
matches USER-only baseline. Automatic End produces USER+assistant2, immutable
canonical USER prefix, original source and cursor20/195158bytes BEFORE any manual
post-exit sync. Thus a manual operation did not repair the result. The final
manualsync adds0/changedfalse/revision2 and leaves complete canonical snapshot,
source and nativebytes unchanged. Controller's actual byte-prefix checks pass;
exported full graph/line hashes independently preserve the ancestry and physical
prefix between captured reply17rows and after-exit22rows. Native private/system
message bytes were intentionally not exported; this is not their rehash/replay.

## Genuine managed End and original worker stop

One initial Core timer188/birth1796006543.0/originalagent uncommon-marlin-gaj5,
every1h/checkinterval1h, was running immediately before exit. No watcher/second
worker/delivery tick was used. After End it is dead and its records are gone;
originaldescriptor/owner remains unchanged. Actual sampled managed hook216 has
nativePPID61. Raw trace independently shows:
- MCP141 diesSIGTERM1796006551.049386 after Native's SIGINT then SIGTERM;
- actual managed hook216 firstexec1796006551.110667;
- hook216 kill(188,SIGTERM)0 at1796006551.817710 and timer188 receives that signal;
- timer188 exit_group0 at1796006551.831304;
- managed hook216 exit_group0 at1796006551.842465;
- Native61 split exit_group0 begins1796006551.862366/resumes.862434.

Managed execution lifetime0.731798s is below native3s. This proves actual captured
receipt finalization and original timer termination after MCPdeath in the tested
normal exit, not a natural hourly timer poll or fixture forcedkill. No observer
ack/wrapper supplies authority. Joined raw childstdin reads contain no observed
EOF; childdeath is SIGTERM, not an inferred EOF/clean child exit. One ordinary
TTY is distinct from output-onlyrenderer; all11action frame hashes verified.

## Scope and remaining closure work

All HTTP/model counters within frozen caps, MAIN1/TITLE0, no fixture rejections;
proxy traffic locally503/notforwarded. Exactpayload/from remained UNCERTAIN5
before actual model consumption. r7's independently accepted busyDEFERRED/no2nd
proof stands; r8 did not replay that scenario. This acceptance qualifies normal
explicitopt-in LinuxARM/Claude2.1.295 only, not arbitrary releases/platforms,
unsafe queueing, clear/resume/autoflag behavior or additional native turns.

Manager/developer can finish offline split-syscall regression, reusable current
acceptance/documentation and final task check synchronization using retained
artifacts. Do not relabel original raw case as an overall driver pass or require
Native replay merely for parsing. Final task/capability audit remains separate;
no further product fix is indicated by this qualified actual result.
