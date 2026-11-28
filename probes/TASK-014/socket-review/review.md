# TASK-014 read-only socket evidence assessment

Reviewer reviewer/1, 2026-11-28. Exactda96adae5c0198e69b2b485a7e29bdb2e3b1366c.
Verdict: narrow fixture mechanics independently verified; no correction to those
observations. This does not verify a production protocol, registered Core owner,
sender authorization, lifecycle/reload/writer authority, admission or full adapter.
TASK-014 and TASK-018 remain incomplete.

Read scope/findings, exact script, recorder-socket.ts, PTY controller, generator,
raw reports/traces and FEATURE-010 R1 with existing lifecycle/audit requirements.
The extension uses builtin node:net in the real native Pi process, not a helper
daemon. No product/common/capability or native JS modification is included.

## Independent replay and provenance

Exported immutableda96ada with git archive into
`/tmp/git-harness-review-pi-socket-da96ada`. After the developer's resource-clear
boundary, ran once from that snapshot's works/:

```
uv run --locked python ../probes/TASK-014/run-native-probe.py native-socket-exact.py /tmp/git-harness-review-pi-socket
```

Use an unused output directory. [Raw independent replay](replay/) passes with
script SHA25634ba93d9e13a94cb5fce5c047393ed6a589590d1bebad24273fc543da3afcc24.
`verify-provenance.py` checks embedded controller/extension equality against exact
Git blobs,165 retained native root JS digests, script/driver hashes and exact
independent driver metadata equality. [Provenance](provenance.json). Run from
repository works/ with `uv run --locked python ../probes/TASK-014/socket-review/verify-provenance.py`.

Image71f4d2 contains sourcea65334f; there is no product overlay or assertion that
it contains the entireda96ada tree. Native Pi0.80.6 entry, Node22.19.0/addon and
all165 root JS digests are checked inside each invocation. Retained provisioning
chain remains qualified; this is not an independent client rebuild.

The real normal session-only trust UI is selected in the generated workspace.
Actual TUI PID56 (controller55) hosts the endpoint. Parent0700/socket0600 and UID
are checked; per connection SO_PEERCRED matches independently spawned PID/UID/GID,
with unchanged /proc native birth after the request. Two exact fixture ID requests
return observed; wrong agent and session each return unknown. Exactly two native
readonly getter actions are recorded. No registration/stop/send action occurs.

Duplicate-key JSON, malformed JSON, multiple concatenated frames,4097 bytes,
partial-frame idle timeout and invalid UTF8 all yield no response/action. Source
checks include a4096-byte incoming limit, fatal UTF8 decoding and canonical
one-LF/field-order validation before native readonly use. Exactly10 AF_UNIX
connects to `/tmp/task014-socket-04pH15/endpoint` appear in the actual controller
syscall trace; these are socket traffic evidence, not provider-port traffic.
Zero provider requests/rejections are independently recorded.

Real child IPv4/IPv6/DNS denial(errno101), positive grandchild tracing and full
metadata-only child auditing remain enforced. Private HOME/PID/network-none
container, no mounts, bounded CPU/memory/PIDs, no-new-privileges, only SYS_PTRACE.
Normal /quit exits0/no force; socket absence after quit and container removal are
asserted. No inference, user state, native patch or trust bypass. No reviewer
native run/container remains. Product suite reruns are unnecessary for probe-only
source/evidence; previous codec/reload verdicts are unchanged.

## Qualification and unproved boundaries

The fixture agent_id is random extension-local data, not the registered Core
agent_id or authenticated owner binding. Caller independently knows its private
child process and reads a fixture descriptor; this is not discovery from hostile
or restored descriptors. SO_PEERCRED authenticates the peer for that connection,
not caller entitlement or exclusive logical writer ownership. No challenge-replay
falsification or server/descriptor-path swap/reuse attack was added in this single
exact replay. Mode/UID is checked before traffic; full path-chain/UID/executable/
boot/restored-descriptor tampering and post-response path revalidation are not
proved. Never use a newer descriptor to identify an old callback's authority.

The700ms setting is a socket timeout; no explicit absolute request-deadline state
or connection-count limit appears in the fixture. The actual test covers one
idle partial frame, not fragmented slow traffic or resource exhaustion. The
4096-byte cap is incoming data; there is no separate general response cap. The
one-frame tests do not establish rejection of every possible packet partition
or delayed extra frame. These are limits for future protocol work, not new
requirements or failures of the six recorded negative observations.

Only normal current-instance quit/owned endpoint absence is established. Parent
removal is attempted but not asserted; no post-quit connect/no-autostart, reload,
replacement, socket reuse, abrupt death or stale helper was tested. Source relies
on Node server.close for owned unlink; it does not prove replacement-path safety
against concurrent mutation. Current getter success cannot override the separately
verified reload invalidation counterexample. No cross-UID/macOS/Windows behavior,
Core expected-owner transaction or positive admission receipt is verified.

A full implementation still needs verified owner binding, lifetime/mutation and
protocol/cleanup behavior under existing requirements. Preserve these explicit
limits before any product integration. LICENSE and peer work remain unchanged.
