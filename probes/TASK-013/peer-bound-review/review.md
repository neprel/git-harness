# TASK-013 peer-bound evidence assessment

Reviewer reviewer/1, 2026-11-28. Exact submission
b433be6220344aa068831d209cdc069c5d97a204; manager scope91f2193.
Verdict: the qualified native Linux view-exchange evidence is independently
verified. No submitted positive/revoked/unknown assertion was falsified by the
review runs. No product integration, neutral contract, registration/stop authority,
exclusive writer, adapter support or full TASK-013 acceptance follows. Keep the
task assigned/incomplete. Existing ownership/history guards remain unchanged.

## Source and provenance

Read task scope, peer feasibility/findings, plugin, helper, phase/root controllers,
generators, exact script, raw reports and reviewed audit foundation. Requirements
remain FEATURE-002 R2/R3/R5, FEATURE-003 R1/R2, FEATURE-006 R3, FEATURE-009 and
FEATURE-011 R7. The protocol is a probe, not an implementation of those lifecycle
requirements. No product tests were changed or represented as accepted by this
review.

`verify-provenance.py` checks five embedded overlays byte-for-byte against Git:
foundation35c8e36 plus peer helper/plugin/two controllers atb433be6. It checks
script SHA7680ed804a8a159222e8a8121cad58b08b755b3445a47bb49bc336649bf2dab0,
driver digest, six Python module compilations, and independent exact-replay driver
metadata equality. [provenance.json](provenance.json). The image has base
source23e4660 and exact overlays; it is not a wholeb433be6 source image. Native
2.0.23 executable hash371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671
and ARM ELF183 are checked inside each run against the pinned manifest. This
review does not independently rebuild the binary from upstream source.

## Independent native runs

Exported b433be6 via git archive into `/tmp/git-harness-review-peer-b433be6`.
From its works/ ran:

```
uv run --locked python ../probes/TASK-013/run-native-probe.py native-peer-bound-exact.py /tmp/git-harness-review-peer-exact
```

[Exact replay](exact-replay/) passes12 first-view and14 later-view assertions.
Actual TUI-owned Unix socket exchanges verify PID134/UID0/GID0 and expected birth,
namespace/executable around the response; the backend is a distinct process.
First current, home-old revoked, same-process A-B-A new current/old revoked,
foreign view/token/SID unknown, hot-reload fresh current/old endpoint unknown and
exit unknown all reproduce. Frozen old End closures launch helpers after A2 is
current; both return verified revoked with exact old fields/challenge and helper
exit0. Their recorded attempted current label cannot replace the captured token.
This is a label-selection assertion; it never invokes registration or stop.

Malformed/oversized/incomplete requests and held/oversized/malformed responses
return unknown after kernel peer verification. Incomplete/held1s controls finish
in1.0037s/1.0022s, allowing ordinary scheduling overhead. Other invalid frames
finish in0.21-0.31s. No normal controller exit is force-killed. The intentionally
killed concurrent view exits-9 and becomes unknown; another view remains current.
The same backend remains busy after that death and alive after all views exit.
Counts4->5->5 separate the one held fixed turn from read-only exchange/replay.

The wrong-process fixture has valid directory/socket modes and a configured
forged-current response, but kernel PID refusal occurs before any request bytes.
It records0 received bytes. This is a valid wrong-peer negative, not a delivered
forged-response test. Submitted stale-ack checks are pure validator checks using
real native data; the original report correctly states that limitation.

## Additional on-wire falsification attempt

`prepare-onwire.py` reads immutableb433be6 and changes only the TEST plugin and
phase controller. The actual client, peer helper, audit foundation, provider,
denial rules, native config and cleanup stay unchanged. It embeds an adversarial
plugin reply branch and extra assertions; generated sources and hashes are
retained here. Reproduce preparation from repository works/:

```
uv run --locked python ../probes/TASK-013/peer-bound-review/prepare-onwire.py
```

Then run the immutable snapshot's driver from its works/, with absolute path to
the generated `native-peer-onwire.py` and a new absolute output directory. This
review used `/tmp/git-harness-review-peer-onwire`.

[On-wire replay](onwire-replay/) passes with all baseline controls retained. The
actual native Bun listener, still authenticated as PID134 by SO_PEERCRED, sends:

- A saved first-current acknowledgement with an old challenge to a fresh request.
- A matching-challenge acknowledgement with a foreign token.
- A response with a duplicate challenge key.
- After A2 activation, a fresh-challenge response carrying A1's expected witness.

Each exchange returns unknown/invalid, with kernel peer134 recorded. Thus the
binding/duplicate checks also refuse malformed authority delivered through the
correct native server process. This closes an experimental coverage gap; it is
not proof against a compromised native process that deliberately issues a fully
matching false acknowledgement. Normal current/revoked controls still pass.

Both runs enforce private HOME/PID/network-none containers, no mounts, finite
CPU/memory/PID limits, no-new-privileges and only SYS_PTRACE for tracing. Mandatory
real IPv4/IPv6/DNS denials(errno101) and positive traced grandchild pass before
native roots. Metadata-only child tracing remains enabled and actual fixed
provider-port traffic is present. Five fixed provider requests per run, zero
rejections. No paid inference, user sessions or external provider. Both native
backends finish stdin-EOF0; containers removed. No reviewer native run remains.

## Limits and decision

The helper's full expected identity is fixed before connect; it rechecks process,
socket/parent inode/mode/UID and exact challenge/view/token/SID. JSON PID claims
alone cannot pass. The native plugin's known-token map and per-setup nonce give
observed per-view activation distinctions, not an exclusive logical writer.
Concurrent views both current while the same backend writes is an explicit
counterexample to treating view current/revoked as backend ownership/liveness.

This UID0 Linux ARM fixture does not establish macOS/Windows, cross-UID security,
boot-restored witness handling, ancestor-path tamper resistance, secure installed
helper provenance, or arbitrary manual caller entitlement. A private socket and
server peer authenticate this exchange's server process; no client-authorization
scheme is implemented. A nonce read from today's descriptor is not immutable old
callback authority. The trusted extension closure is the tested origin boundary.

Acknowledgements omit endpoint/OS fields, but the helper independently validates
those against the frozen expected witness before and after this exchange. Their
future integrated handoff must retain that whole binding, not trust the small ack
alone. No installed expected agent_id/runtime_id binding, atomic register/stop
transaction, post-lock revalidation, helper installation/version pin, crash-safe
cleanup or native shutdown budget proof exists here. Results are snapshots; an
activation can change immediately afterwards. No authority survives an unknown
endpoint, reload or dead view. Unexpected path removal/reuse must not become
revocation permission. Repeated setup cleanup and crash leftovers are confined
to private fixture lifetime; production GC/resource bounds are unproved.

No correction to the qualified submitted evidence is required. Any proposed
integration must separately define and prove the missing lifecycle/mutation and
origin boundaries under existing owner workflow before common contract changes.
TASK-013/018 remain incomplete. Original artifacts, LICENSE and peer WIP preserved.
