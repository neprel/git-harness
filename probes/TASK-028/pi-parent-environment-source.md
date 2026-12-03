# Pi captured parent environment: source-supported padding counterexample

Source-only TASK-028 follow-up to actual46973348681 invalid captured HOME during
prepare. No product edit, Native client invocation, native replay or hosted Intel
causal verdict. Accepted source0c88 and actual failure remain unchanged.

## Primary source facts

Pinned [libuv22.19 proctitle.c](https://raw.githubusercontent.com/nodejs/node/v22.19.0/deps/uv/src/unix/proctitle.c)
calculates original argv storage capacity, then title assignment copies title
and zero-fills its remaining capacity. This leaves unused original argument
storage as NUL padding for short titles.

Locked [psutil7.2.2 macOS proc.c](https://raw.githubusercontent.com/giampaolo/psutil/release-7.2.2/psutil/arch/osx/proc.c)
reads KERN_PROCARGS2. Its environment routine uses original argc, consumes that
many NUL terminators after the executable prefix, and begins environment copy
immediately there. Copy stops if that position is NUL. It does not skip remaining
post-argv zero padding. A short replacement title can leave that position inside
padding. The source also documents restricted-process environment unavailability;
that separate condition is not established for the actual Pi failure.

[Apple XNU11215.81.4 sysctl.h](https://raw.githubusercontent.com/apple-oss-distributions/xnu/xnu-11215.81.4/bsd/sys/sysctl.h)
declares CTL_KERN1, KERN_PROCARGS2=49, and KERN_ARGMAX8. PROCARGS2 is under
APPLE_API_UNSTABLE, the same existing OS API used by psutil. This is not a newly
invented cross-platform format guarantee. [Hash facts](pi-parent-environment-source-facts.json)
retain verified source URL/bytes/SHA; upstream copies remain private outside Git.

## Ordinary-process reproduction

From works/:

```sh
uv run --locked python ../probes/TASK-028/check_pi_titled_parent_environment.py
```

[Scalar results](pi-titled-parent-environment.json): actual local Darwin ARM64,
ordinary Node26.12.1, locked psutil7.2.2; NOT pinned Intel Node22/actual Pi.
Both child processes have exact synthetic environment, canonical temporary HOME,
relative profile override and Core directory/file/history/registration overrides.
Children report only ready/version/HOME-present/sentinel booleans; no raw values
or PID are exported. Normal input exits both0. No SDK, client, credential or paid
inference is used.

Untitled Node: psutil observes HOME and sentinel correctly. Titled Node (`pi`):
Node itself still sees HOME+sentinel; psutil sees neither, with argc3/two empty
arguments. Probe uses ctypes to read same parent's KERN_PROCARGS2, consumes original
argc then skips remaining NUL padding before decoding environment entries. It
recovers the entire exact synthetic environment in BOTH cases; titled case skips
222 padding bytes, untitled0. No environment substitute or default is supplied.
The probe bounds allocation to positive SC_ARG_MAX <=4MiB and never persists raw
kernel data. The allocation bound is a probe safeguard, not a product interface.

This reproduces a concrete same-API padding loss and demonstrates a candidate
retrieval correction. It is consistent with actual Pi metadata; it does not prove
that exact mechanism caused the hosted Intel run. Missing/invalid actual captured
HOME and source mapping remain the actual evidence, with last-known-frame and
last-matching-rendered-warning qualifications.

## Minimal proposed product scope for manager/reviewer

Replace ONLY Darwin's parent environment retrieval in Pi native.snapshot with
bounded same-parent KERN_PROCARGS2 parsing that accounts for post-argv padding.
Keep Linux parent.environ() unchanged. Reuse existing six selected environment
keys, default semantics, same parent PID/create-time/UID/cwd/executable/argv/profile
checks and final full snapshot equality. Keep all Node/CLI/resource hashes,
ownership/history/lifecycle guards, budgets and runner selection unchanged.
No helper/current/SDK/user environment fallback, HOME default, process census,
process memory access, dependencies or broad shared abstraction.

Malformed/empty/restricted/failed kernel reads must refuse rather than silently
invent environment. Tests need original counterexample, exact six-key recovery,
empty/missing HOME and wrong/mutated profile refusal, truncated/malformed data,
read failure and unchanged resnapshot/Linux behavior. Original reviewer coherent
source review precedes any manager-coordinated actual run. No product edit or
new actual run is included in this proposal. TASK028WORK/016held retained.
