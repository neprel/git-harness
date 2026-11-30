# TASK-027 final requirement/evidence map

Scope: approved FEATURE-003/006/008/011 and TASK-027's existing configured,
explicitly opted-in ordinary Claude TUI. Owner clarification defers automatic
Core-run development-channel flags. TASK-012 owned fallback/history and TASK-025
captured Environment remain accepted. Owner decision2026-11-30 explicitly removes
internal development v2-to-v3 migration from first-release scope: the product is
unreleased and has no user history. Manager recorded this in current FEATURE-008.
Reviewed source9878de3/artifacts9807c1da remain unchanged.

| Task criterion | Current source/checks | Independently assessed actual evidence and limit |
| --- | --- | --- |
| Official protocol/pin/normal opt-in/fixed mock route | Claude MCP stdio/channel_wire/channel_binding/configuration; source-findings/bootstrap-and-binding reports | Source review plus r7/r8 normal consent/eligibility mocks; exact2.1.295 LinuxARM64 binary cfb9dc13. Real account entitlement is not assumed. |
| Minimum Claude-local implementation/config preservation | channel/channel_server/channel_wire/channel_binding; unit framing/identity/config tests | Accepted837f819 source correction; no new dependency, common service/interface, callback store or broad policy resolver. |
| Primary delivery to the existing plain-terminal TUI | Actual parent/SID/cwd/home/selected target and explicit opt-in; common Core routing tests | r7/r8 one ordinary TUI verified apart from cat-only tmux renderer; exact channel payload reaches MAIN without second Claude/headless launch. |
| Exact payload/from, idle wake, busy safety and uncertainty | Unit exact/literal/poisoned-output/option-boundary/real Core routing tests; current native test node | r7 exact Unicode/newline/slash/from UNCERTAIN5->MAIN; actualbusy DEFERRED3/no secondMAIN. Native void write is not admission; no queue promotion. r8 preserves exact real USER+assistant in a fresh v3 stream. |
| Channels first, safe definite fallback only | Actual common delivery path tests with Native/tmux outcomes; owned composer tests | r7/r8 use native channel; TASK012 accepted fallback unchanged. Possible write has no retry/fallback. |
| Original-owner lifecycle/history/Environment | Real Core/worker tests; graph-v3/strict affected old-prefix refusal; End verified parent/existing receipt/finalize | r8 real full22row graph, USER5->fourattachments->assistant10. AutomaticEnd appends previously unsynced assistant/cursor beforemanualnoop; actualhook216 killsoriginaltimer188 afterMCPdeath in0.731798s/normalexit. No unpaired/replacement authority. |
| Maintained current-product acceptance and packaging | tests/native/test_claude.py::test_channels_existing_tui plus channel_* support, portable TLS/renderer/graph/split-exit oracles; final standard QA | Current-environment suite promoted from acceptedr7/r8 oracles, no archived wheel/report as runtime. Promotion source/portable/collection only; no fresh Native run is claimed. Source9878de3/artifact9807c1da independently accepted at a7c7816; owner first-release scope resolved, original whole-task review pending. |

r8's original driver1/capsuleFAILED (split-syscall parser min(empty)) is preserved.
Separate qualified actual proof and corrected offline analysis are independently
accepted in observation-review/r8-review.md and r8-offline-parser-review.md.
The maintained parser carries that regression forward without rerunning Native.

SEND metadata is enabled only for supported LinuxARM2.1.295. Its meaning remains
UNCERTAIN/no receipt, busyDEFERRED/no queue; conditional runtime identity/selection
checks still govern every operation. Other platforms remain unsupported. Direct
normal exit is verified, not universal clear/resume re-enrollment. Core-run argv
is unchanged and automatic Channels opt-in remains deferred.

The native manifest adds only native_delivery -> current Channels node. Busy
queue and nested native launch layout stay missing; selected nested auxiliary
path is not nested launch discovery. The all-case adapter gate continues to fail
for those missing cases; no CASES/gate waiver is introduced. The individual native
node is explicit opt-in under existing private confinement and requires canonical
Docker loopback host mappings/bind443/TLS verification. Migration routes, TASK-018
and hosted release remain separate and open. Root LICENSE/AGENTS owner changes
are preserved, never modified/staged by this work.


## Owner-resolved first-release checkpoint scope

The real-Core audit and both private corrections are retained in task/review
history. Source9878de3 preserves ordinary v2 current/saved/recursive selection,
no-op/appends and all guards. Selected interpretation-changing channel history
conflicts before publication; fresh v3 retains actual r8 behavior. Original
reviewer accepts the corrected component at a7c7816, including198focused checks
and exact95Git/wheel/sdist verification.

The prior material compatibility question is RESOLVED by the owner's explicit
2026-11-30 decision: no migration is required because the product is unreleased
and has no user history. FEATURE-008/task/coordination record the decision.
Channels acceptance therefore uses current v3 history. Keep reviewed ordinary v2
behavior and ambiguous refusal without further compatibility work or common
lineage/migration changes. Historical pending decisions and findings are not
erased. This owner scope clarification is not a claim that a migration was built.

Executor evidence is complete for the seven TASK027 criteria under that scope.
Final source9878de3, evidencea9a0a69, componentacceptancea7c7816; current artifacts
in works/dist/task027-v2-prefix: wheel9807c1da1daf77f43ac5262957ed8c228dee490198220746d6694c977c2ce1d3,
sdist6eb6440661665e9d24de9d3e196729c2162244e521bea4009568395c662b4744.
2858portable macOS+Linux/10nativeexcluded, truebranches85.24590%/85.37882%;
Ruff251/requirements/build/29distribution/393cleanwheel/95exactruntime files.
No runtime change/repeated passed cohort/Native replay for this decision.
Submit to original reviewer for WHOLE TASK acceptance; developer does not approve
or close own work. TASK015 waits until task moves to done; TASK018/routes/release
remain open. Root LICENSE/AGENTS owner changes remain untouched.
