# Initialized-profile sidecar startup — source preflight

Preparation only, following manager's normal setup decision and
[documentation assessment](agentapi-discovery-findings.md#normal-initialization-before-configured-launch--preparation-decision).
Actual071a73d/7930234 independently qualified bffbe22 remains unchanged: Native
read global config and rewrote it; POSTinit enablement was not retained. This
preflight does not assume migration removed the entry or CLI lacks sidecars.

## Two ordinary phases, one private profile

Use existing pinned LinuxARM1.5.20 client,456eb1 image, private normalHOME/TMPDIR,
no XDG overrides, same ordinary PTY/View/renderer and normal consent logic.
There are TWO intentional ordinary TUI launches, not a retry of a failed phase.

1. initialize: generated private CLIsettings only; no sidecar manifest/global
   sidecar enablement seeded. At stable normal composer capture only globalconfig
   hash and selected entry presence/Boolean. Require exact sole empty > row,
   cursorx2, active bracketed-paste mode, stable double frame/cursor recapture and
   actual PID/birth. Send documented Ctrl+D (one byte0x04) ONCE at that empty
   composer. If Native displays exact `press ctrl+d again to exit`, send a
   SECOND0x04 ONCE with the same PID/birth. This is normal explicit confirmation,
   not a process/model retry. No further keys. No /exit text, slash-menu handling or Enter is used. Manager chose
   this normal-exit diagnostic correction after actual92986a6/ec9bf8c and confirmation observed509398f; official
   [CLI reference](https://antigravity.google/docs/cli/reference/#default-keybindings)
   documents this key for an empty prompt. Require actual Native exit0, nonforced
   cleanup and fresh final config snapshot. This is controlled fixture input,
   not product safe-terminal acceptance; never retry or type a model prompt.
2. configured: only after first controller0/full complete audit/zero model and
   successful normal initialization. Also check previous PID/birth is absent; then remove the old owner.json BEFORE
   constructing the configured View. This lets an early marker wait for the new
   owner file instead of consuming the exited owner (review bf0e35c/R1).
   While Native is stopped, parse initialized config (object/sidecars map/exact
   entry object/Boolean/64KiB bound), selectively set only the exact selected
   sidecar enabledtrue and preserve ALL other keys. Install SAME command manifest,
   restartnever, no projectId. Retain safe selected-entry before/after facts,
   config/manifest/Python/marker hashes and executable checks. Missing/malformed
   config refuses. Start ordinary TUI once with SAME initialized HOME/workspace.
   Newowner.json carries currentPID/birth for existing marker origin checks.
   Observe12s, take post-init/final selected-entry snapshots, existing bounded
   redacted logs and optional marker. No live configuration writes/restoration,
   listener inventory, protocol guess, API call or sender agent.

No second phase on initialization timeout, forced/nonzero exit, provider refusal,
missing config/command, incomplete audit or exception. Each phase controller12s,
run_audited_client25s, existing outer85s TOTAL. Two separate full traces and phase
reports retained; existing16MiB parent/2MiB controllerNative limits unchanged.
Normal exit is required only for the initialization prerequisite. Configured
forced cleanup remains qualified; it cannot prove process End semantics.

## Audit and evidence

Use unchanged common native_isolation/positive-grandchild/full network audit and
fixed file_witness_strace metadata shim. NO pathfilter/read/write/execve/envpayload
tracing. Existing networknone/DNS127/init/resource/capdrop+ptrace/no-new-privileges/
no mounts or ports/knowncontainer export-before-remove/absence verification.
Each phase has an independent strict provider: positiveMain0/API0; no readiness
signal, seed, hooks, history collector, account/cloudtunnel or paid inference.
All unexpected/exhausted requests fail; known auxnegative<=1 PER phase as before.
Full bounded normal tracer completion, valid finalreport and newline trace required;
fulltrace authoritative beyond first128 open summary. Both phases must be complete.

Fresh initialized-sidecar-confirm-result only, containing initialize.trace/initialize.json,
configured.trace/configured.json if reached, capsule.json, optional sidecar-start.json
and outer driver ledger/stdout/stderr. No raw globalconfig or tokens exported.
Startup marker only proves qualified native-managed launch; public adapter,
existing-TUI API delivery, registration and native history admission remain open.

## Preparation checks and execution gate

Focused tests cover preservation of native/plugin/other-sidecar fields, missing/
false/true selected entry, malformed schemas refusing overwrite, strict initial
exit predicate, capsule refusing second phase after forced exit, both independent
trace reports, actual initialize controller's one Ctrl+D/optional exact-footer confirmation/no-sidecar path and
actual configured controller exposing no stale owner during View construction.
No Native binary is copied or run in preparation. Existing shim privacy/network
control evidence remains sidecar-config-preparation-linux.json; unchanged6/12/22
cohorts/full suite are not rerun. Linux prep verifies all169 bindings, focused
checks, View/Renderer prerequisites, and removes its Native-free container.

Entrypoint initialized_sidecar_probe.py --capsule from works/ using same isolated
outer driver pattern; manifest initialized-sidecar-confirm-manifest.json. Original reviewer
must review exact source/preflight, then manager must authorize finite TWO-phase
scope. No current Native authority; previous conditionalONE is already consumed.
