# TASK-028 compiled test ps candidate — WITHDRAWN, evidence retained

Manager withdrew this source-evaluation proposal after owner steering. STOP: no further C/clang branch work, consultation request, fixture/product integration, compiler dependency or Native execution. Existing ordinary evidence and own source are retained as history; no files deleted.

The available system compiler/headers can produce a33-line test-only kernel utility that passed the first successful ordinary truth control at the unchanged1s limit. This is an alternative source-only candidate requested by manager after Python preflight failures, NOT selected fixture/product implementation, hosted Intel proof, Native readiness or timing-cause closure. Existing Python implementation remains unaccepted while its prerequisite fails; reader representation change can be assessed separately.

## Exact existing timeout scope, no repeat

[Retained source-scope facts](claude-ps-timeout-scope.json): the final strengthened ordinary control's child exited1 BEFORE READY with retained TimeoutExpired and IsolationUnavailable classes. The source executes preflight() before READY, and that preflight has exactly one subprocess.run timeout=1 against bare private ps/current ordinary PID. The outer READY-failure branch's communicate(timeout=2) returned normally and emitted the closed child-exit facts; a parent timeout would have raised instead. The later outer communicate10 is reached only after READY. Thus the timeout scope is the inner1s helper invocation, NOT outer ordinary result capture. No exact raw exception argv/timeout payload was retained, so those values are source-derived, not claimed raw-log recovery. Physical scheduling/import/launch latency remains UNKNOWN. No failing preflight was repeated for this investigation and no limit was increased. All old Python timeouts and failed copied-system-ps candidate remain preserved.

## Already available toolchain, no installation or privilege change

Read-only filesystem/header checks found existing CommandLineTools clang17.0.0 (clang-1700.6.4.2) and MacOSX26.2 SDK libproc.h/sys/proc_info.h. Public system proc_pidinfo/PROC_PIDTBSDINFO fields provide real UID and full birth tv_sec/tv_usec. Existing headers declare the primitive available since MacOS10.5. No upstream source/header snapshot copied into Git. The first compile without an SDK root failed errno.h-not-found; selecting the ALREADY present SDK with -isysroot corrected the build setup. No compiler/SDK/dependency was downloaded or installed. No system or Native binary was copied, signed, stripped or modified; no setuid exemption or sandbox relaxation.

## Minimal helper and proof

[Own C source](claude_ps_compiled_candidate.c), [ordinary control/repro](check_claude_ps_compiled_candidate.py), [first successful structured result](claude-ps-compiled-candidate-observation.json). Only exact -o/lstart=/-p/boundedASCIIknownPID argv accepted, otherwise exit2/zero kernel calls. It calls proc_pidinfo for that SINGLE PID, requires same real UID and positive representable seconds, formats actual birth with C locale/gmtime/%c, then performs a second known-PID info read and requires unchanged real UID and BOTH seconds+microseconds. Exactly two kernel read sites, no census/descendants/other PID, subprocess, Native query or metadata/file writes. Unknown/unreadable/foreign/changed record returns1 without stdout. This OS utility reports data, not input/registration/liveness authority; existing product guards stay required.

The local ordinary Python target itself inherited the exact current confinement profile. The actual system /bin/ps oracle ran OUTSIDE that profile for the SAME child before+after. Candidate bare ps through private PATH, outside and inside profile, returned EXACT matching token/exit0/no stderr within1s TOTAL measured wall time. First outside invocation547.198ms; first inside30.751ms; Channels-shape outside3.747ms/inside8.773ms. Four distinct truth cases, no failed-case retry/warm loop. Child birth unchanged/normal exit0; reaped PID refused with empty stdout/stderr. C kernel-call shim unit controls cover valid2reads, read-error1, foreignUID1, changedUID2, changed-seconds2 and changed-microseconds2; eleven invalid argv forms causeZEROreads. Shim data is synthetic unit evidence only, never a Native field/file injection. Actual ordinary oracle comparisons use real kernel data, not shim/product formatter.

The compiler ran only as an ordinary existing OS tool with explicit existing SDK. Private candidate binary was mode0700 and removed with its temporary root; only own source/hashes/scalars are in Git. Local ARM/compilerSDK proof does not establish hosted Intel tool availability, all-case functionality or reliable future cold launches. It demonstrates a feasible smaller implementation without Python interpreter startup in the utility; it does NOT diagnose why Python exceeded1s or guarantee that C can never time out. A selected implementation must keep ONE ordinary current-PID preflight at1s/failclosed/no retry before Native, independent expected-kernel-token equality and existing PID/birth/UID/hash/cwd/file-process guards. No actual dispatch follows from this consultation candidate.

Reproduce once from works/ (ordinary processes only):

```sh
uv run --locked python ../probes/TASK-028/check_claude_ps_compiled_candidate.py
```

Historical next-step consultation request is WITHDRAWN; do not proceed with this candidate. No new implementation framework, installed dependency, product binary/public configuration default, Native input/query/pin/budget change. TASK-028 WORK/TASK-016 held; cycle gated Claude; root LICENSEfac6 preserved.
