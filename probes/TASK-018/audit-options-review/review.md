# TASK-018 interim audit option review

Reviewer reviewer/1, 2026-11-28. Foundation35c8e36c4d948d01ad408fd651badabca7e8ac2d,
evidence82ac539bf73c76a5bb058d6fb39d3f8c45358df6. Interim result: verified; no
correction requested. TASK-018 remains assigned/open with native/hosted/all-route
acceptance absent. No adapter support, release or publication acceptance.

The source delta only adds strace `-v`, changes `-s 256` to `-s 0`, extends
regressions and updates testing documentation. Audit parser, syscall selection,
network-denial rules and cleanup remain unchanged. Option parsing precedes `--`;
the tests preserve a native `-s native-session` argument after that delimiter.
Both later-external IPv4/IPv6 sendmmsg cases are covered, including a partial
success return. No runtime product source or dependency changes.

Independent checks used a git archive of82ac539 at
`/tmp/git-harness-review-audit-35c8e36`, without shared WIP or user state. From
that snapshot's works/:

```
uv run --locked pytest -q --no-cov tests/unit/test_native_isolation.py tests/unit/test_provisioning.py
uv run --locked python ../probes/TASK-013/run-native-probe.py audit-foundation-options.py /tmp/git-harness-review-audit-options --image sha256:51c96ebcd6ce9c4896da5e4f512bd94011758ab45a01e67f4f5610b93c2949ad
```

40 focused checks pass ([focused.log](focused.log)). An initial command named a
nonexistent test_native_provisioning.py and exited4 before collection; corrected
to the existing test_provisioning.py. No product or tests were edited. The narrow
test-foundation delta does not require another entire portable-suite run; executor
1084-pass evidence is not represented as an independent full-suite reproduction.

Independent [replay evidence](replay/) passes. The exact script transparently
overlays the foundation module in a fresh disposable Linux arm64 container; it
does not launch native clients. Native fixture image/source remains23e4660, not
a complete35c8e36 repository. `verify-provenance.py` checks that embedded module
bytes equal the immutable35c8e36 Git blob and SHA256
60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950.
It checks script/driver hashes and exact independent driver metadata against
executor evidence. Run from works/:
`uv run --locked python ../probes/TASK-018/audit-options-review/verify-provenance.py`.

The replay records25 effective invocations, each with exactly one `-v` and one
`-s 0`; the wrapper logs arguments then execs the real strace without rewriting
them. Binary hash matches retained executor evidence. Connected/unconnected IPv4
and IPv6 sendto/sendmsg/sendmmsg retain decoded destinations and full arrays.
All nonaddress quoted fields in the positive traffic trace are empty, including
header/body sentinel buffers. This is empirical proof for this strace/platform,
not a universal promise about every possible client diagnostic or OS tracer.

Actual child IPv4/IPv6/DNS denials return errno101. Positive grandchild loopback
capture passes. Every external connect/sendto/sendmsg/sendmmsg attempt in both
families is rejected by the unchanged parser; real DNS is rejected. In mixed
sendmmsg, the first loopback datagram succeeds (return1) but the expanded second
external destination is still observed and rejected. Missing/empty/malformed
positive-preflight evidence refuses. An actual version-only invocation can have
an empty trace after the mandatory successful preflight; that is not equivalent
to a provider probe with no expected loopback traffic.

No mounts, network none, private HOME/PID namespace, finite CPU/memory/PID limits,
no-new-privileges and only SYS_PTRACE for auditing. No native client, provider,
credential or paid inference used. Container removal confirmed by driver.
Raw synthetic traces are preserved unchanged. Root LICENSE and peer WIP untouched.

The option correction addresses send-buffer disclosure without hiding later
batch destinations. Future native probes must still prove expected loopback
provider activity and preserve fail-closed isolation/audit checks. Earlier failed
or unavailable audit evidence remains failed/unavailable. No macOS or emulated
x86_64 audit support is established by this arm64 Linux replay.
