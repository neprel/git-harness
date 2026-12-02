# Finite ordinary Core/native composition preflight

TASK-011 / owner-approved CHANGE-008. Source-only prepared fixture; NOT executed.
Original reviewer must assess this exact capsule before execution. This is the
next approved composition gate, not a new owner approval or a support claim.

## Frozen inputs and execution

Product3fb58ec, corrected portable fixture dba5eaf. Full2195Mac/2195Linux checks,
build/29 distribution checks and72 runtime source/wheel/sdist equality PASS at
3e0c3d4. Exact source/wheel/controller/capsule/generator/driver digests are in
owned-core-capsule.json. Wheel6317aa8dd9919d2e5711a28b9af8b91050dfa20e811078ec404e021fba9b2272.
Image sha256:885ac25fdcf723ac100e9e50c48ecec2a97328e4995689be280490f96ef109b6.
Unchanged native pin Codex0.165.0/b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f;
lockee7293355674d1fb886f0603fe4da05fb7b3ddb33dc7b265d083ed8f06f067f2.
Node22.19.0 and existing native-isolation foundation SHA are asserted in capsule.
Owned queue precheck is owned-queue-precheck.md, exact official360319 source;
no assumption that earlier global-daemon admission proves owned behavior.

Prepare only, from works/: `uv run --locked python ../probes/TASK-011/generate-owned-core.py dba5eaf`.
After reviewer preflight only, one execution:
`uv run --locked python ../probes/TASK-011/run-native-probe.py native-owned-core.py owned-core-native --image sha256:885ac25fdcf723ac100e9e50c48ecec2a97328e4995689be280490f96ef109b6`
Do not replay after a failure without returning the exact evidence/fixture to
manager/original reviewer. Do not run old registration-only or prompt campaigns.

## Finite cases and budgets

Exactly four Core `python -I -m git_harness run --target FILE --harness codex`
views maximum; each owns one actual standalone backend and one remote TUI.
Six local mock provider turns maximum, five ordinary CLI message submissions
and one explicit response-loss fault through public Adapter.send. No initial
prompt or model call for registration, no Claude calls, real tokens or inference.
Hard controller95s, audited subtree103s, existing outer Docker driver120s.
Per-view registration observation17s includes unmodified product15s startup;
per CLI8s, observation6s (one drain10s), normal exit12s. Busy local response
hold12s maximum, released in all controller/capsule finally paths. No product
timeout changes. Failure stops the sequence and keeps evidence.

1. New A: actual Core parent/helper launch.json captured before enrollment;
   exact helper children/backend argv/executable, kernel-peer/root before first
   inference and actual known native SID FD ownership. Real background1h timer,
   check, idle message, held busy message, queued message. Response-loss fixture
   sends one real queue frame, shuts read half, independently observes exact
   native pending ID/input through real peer, expects UNCERTAIN and one attempt.
   Release busy, drain, public sync, normal quit. Actual original timer stops;
   backend/TUI exit and captured alias/physical endpoint/private directory gone.
2. New B in SAME cwd/different selected file: no inference. Actual1h timer.
   Fixture creates then corrupts only fresh B Core history index to force final
   sync failure. Normal native exit, expected helper/Core5uncertain, timer still
   stopped, A unchanged and captured B origin still readable. This is deliberate
   final-sync fault evidence, never a claim of successful B checkpoint.
3. Resume A: ordinary Core run with same SID/capturedhome and unrelated private
   caller HOME/CODEX_HOME. Fresh process/label, actual Corehandoff/native SIDFD.
   New timer. Late startup-captured A1 finalizer must refuse without stopping
   successor or changing its descriptor. CLI turn then normal quit. Provider
   context must retain previous A messages/replies; native prefix append-only.
4. Imported C: public Adapter read/write/read and existing HistoryWriter import
   APIs seed a distinct fresh SID plus canonical mapping in fresh targetC. This
   is explicitly fixture setup, not CLI migration proof. Ordinary Core run then
   resumes that verified imported SID, sends one CLI turn with all prior context,
   normal quit and original timer cleanup. Imported native prefix append-only.

Public installed Adapter and existing HARNESSES registry are used throughout; no
fixture private-adapter override, direct register substitute, product monkeypatch
or owner/probe bypass. The one explicit transport-fault subclass is confined to
actual queue response handling in controller, restored immediately, and does not
alter peer/metadata/receipt validation or fake native state. Read-only fixture RPC
queue/list uses exact checked native source. Native normal fixture trust dialogue
is handled by terminal2+Enter if presented; product config never changes trust.
Messages are delivered via real CLI/API; terminal input is trust/DSR/quit only.
No terminal prompt support is being assessed. No boot/reboot campaign.

## Isolation, configuration and audit

Driver creates one fresh LinuxARM Docker container networknone/no mounts/init/
CPU2/memory2g/pids256/capdropALL+SYS_PTRACE/no-newpriv. Source and wheel copied,
never mount host native homes/config/session/socket roots. Private HOME/XDG/
CODEX_HOME/work/bin, env-i, direct pinned native symlink; installed wheel venv
with offline cached dependencies only. Controller asserts installed origin and
Linux fixture paths before native work. NEVER host Codex/Claude help/version.

Existing foundation positive child/grandchild tracing + IPv4/IPv6/DNS denial
controls precede native calls; strace-f audits the whole controller subtree and
final audit runs even on failure. Local OpenAI mock only, at most6 strict requests;
request contexts summarized with marker booleans/digests. HTTP(S) reject proxy
never forwards or resolves upstream; only known raw.githubusercontent.com:443
rejections allowed. Original mock/foundation/license notices unchanged.

Fixture native config explicitly selects local mock/disabled telemetry/update/
catalog/plugin settings and enabled hooks. This is fresh test input, not a
product config edit. Actual public Core config preserves initial native config
bytes, unrelated user hook group and setting, using installed guard helper.
Actual trust consent may subsequently write native trust state in this private
fixture. Known Core helper children only are inventoried; no ambient PID census.
Known PID/birth checked cleanup uses pidfd; any forced cleanup fails the run.
Outer driver always removes the container, including unobserved startup failures.
No exact-native-exit/flush claim after a forced exit. Preserve all failure/audit
evidence; source-scoped acceptance and portable evidence do not accept TASK-011,
TASK-018, runtime capabilities, versions or other platforms/harness routes.

Preparation validation: generator compiles controller/capsule, compares all72
runtime files to frozen Git source; Ruff passes excluding long embedded literal
lines(E501) and deliberate post-Docker-guard imports(E402). No native invocation.
