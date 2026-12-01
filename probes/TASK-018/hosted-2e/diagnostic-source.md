# TASK-018 seven-failure diagnostic source preflight

Original reviewer/1. No corrected Native execution or hosted push yet.
Preserve actual2e seven failures and four passes, especially the one globalcycle.

## Minimal changes

Existing native_isolation support gains a small data-only failure summary function:
case, exception type, source file/line/frame (last4), static stage, controller exit,
and optional original-worker PID/birth-match/alive/status. Max2KiB. No exception
message/body, full path, argv, provider request, transcript, profile or credentials.
Each failed capsule writes one fixed facts file in its existing pytest case root.
Claude/Pi read already-written controller failure JSON before asserting exit;
Claude/Agy preserve original exception source coordinates. Codex samples timer
alive once at the original assertion point, then records PID/birth/status only on
failure; it still asserts that same observed value isFalse, no wait or relaxation.
OpenCode replaces raw stdout/stderr failure output with bounded facts.

Existing runner owns a fresh pytest basetemp and shallowly collects at most11
facts files of at most2KiB into its existing count/hash report before directory/
container removal, including pytestfailure. No new broker, registry, diagnostics
framework, product runtime interface, Native client mode, model, quota or budget.
Three meaningful portable controls cover content exclusion, export-before-removal,
and actual fixture truncate/publication interleaving.88targeted controls PASS8.14s;
Ruff/format299 and actionlint PASS;18Native nodes collect only. Full portable check
is pending separately. Runtime111sourcefiles/wheel237d are unchanged.

Concrete OpenCodefamily fixture correction: command file is written to its own
pending sibling and atomically replaced. Maintained Node fixture pollreads only
the published name. Real-I/O interleaving regression fails old2e route with
JSONDecodeError and passes current route; no Native/Node/model execution needed.
Initial probe failed to import tests because scriptpath omitted works/; corrected
explicit sourcepath and retained both logs. No readiness/availability or lifecycle
assertion is relaxed; OpenCodecustomtargetunknown remains a failed observation.

## Exact diagnostic execution proposal

failed-nodes.json fixes7nodes across5fresh private LinuxARM Docker containers:
Codex1, Claude2, OpenCode2, Pi1, Agy5Maindelivery1. Exclude OCsend/cold,
Agy4Maincheckpoint and the passing globalcycle. Existing controller/provider/
ownership/history/normal-exit/assertion/audit budgets stay unchanged. Direct
pytest explicit client/manifest/nodes, no acceptance-map mutation or partial
required-gate PASS claim. Driver bounds120/360/240/180/90s for those five groups,
no retry. Export existing JUnit counts and bounded facts in failurefinally before
removal; verify exact inner exit/no mounts/networknone and actual containerabsence.
Raw console uses an unnamed temporary file and is never exported.

Data-only prepare_diagnostic.py verifies retained base456eb1... (old prepared50
image deletion remains historical), copies current source/test tree and exact
universalwheel237d, reinstalls it, verifies all111installed runtime bytes against
source, and provisions the unchanged combined pins in a new private path.
Existing base has Python3.12.12/tmux/OpenSSL/strace and uv0.9.30, all observed without
Native execution. Local diagnostic uses that existing tool, explicitly not CI's
pinned0.13.0 or hosted-completeness proof. No new dependency/pin/installer or image
publication; no user files mounted/configuration changed. New data image may be
prepared separately; no Native before original exact source preflight and image/
111byte provenance success. Reuse sourceassessed networknone/loopbackDNS/2CPU/2GiB/
256PID/capdrop+SYS_PTRACE+NET_BIND_SERVICE/privateClaudehosts/audit constraints.

Final genuine hosted required gates still need actualPASS. Diagnostics do not
skip/green a requirement or reopen/replay the accepted globalcycle. Whole018OPEN,
no tag/upload/account change or rootLICENSE edit. Observed causes only; no guessed
runtime/budget fix, broad update-request investigation or new queue/nested variant.
