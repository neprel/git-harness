# TASK-021 independent assessment

Reviewer: reviewer/1. Result: accept the manager's conservative assessment with a
negative design conclusion. No safe runtime lease design is established. The
inode-generation candidate is falsified. This accepts an evidence assessment,
not TASK-011, adapter support, a contract, or a specification change.

## Scope and provenance

Read current SPEC/TASK and FEATURE-002/003/006/007; checked dependencies in done.
Initial evidence is immutable94d295b; private codec/storage revision86bf6f1;
additional authorized fault checkpoint6d93c27c14715a2f8e81ed40b3cd11f2b87aea00.
Compared the candidate, corrected findings, native reports/controllers/traces,
writer helper, native lock implementation and native hook/shutdown source.
`verify-provenance.py` independently reads Git objects and verifies retained
source SHA-256/Git-blob digests against manifests, plus exact fault script/driver
hashes and embedded-controller equality. Results: [provenance.json](provenance.json).
Reproduce from works/: `uv run --locked python ../probes/TASK-021/verify-provenance.py`.
This verifies retained provenance; it does not independently rebuild the client
binary from source. Native client/image integrity rests on the pinned provisioning
chain retained in TASK-011. Driver source68b4757 denotes the base image source,
not a claim that it contains the entire later product revision.

Only private Codex history/storage product modules differ from accepted5ff9e3a.
The adapter scaffold and common ownership rejection remain unchanged. No portable
full-suite rerun is needed for this evidence-only assessment; private module
acceptance remains part of unfinished TASK-011.

## Independent decisive native replay

Exported exact6d93c27 to `/tmp/git-harness-review-TASK-021` with git archive.
Ran from its works/:

```
uv run --locked python ../probes/TASK-011/run-native-probe.py native-writer-directory-fault.py /tmp/git-harness-review-TASK-021-replay --image sha256:3e1fb03db5c1d86acbd024a3a6f42a7521932605da3620a4fb175621d870cf9e
```

The developer's first fault run was committed and finished before replay. Exact
script/driver hashes match. Independent raw evidence is [native-directory-fault/](native-directory-fault/).
The Linux arm64 container has private HOME/PID namespaces, network none, no host
mounts, bounded CPU/memory/PIDs, no-new-privileges, all capabilities dropped except
SYS_PTRACE. Real child IPv4/IPv6/DNS attempts return errno101; positive grandchild
loopback capture passes before clients. Network auditing remains active across
native children; the extra trace syscalls only add file/lock observations. Four
fixed loopback provider requests, zero rejections; announcement CONNECTs are
rejected by the local proxy without forwarding. No paid inference/user state.

Both controller and native daemon have effective UID0 but only SYS_PTRACE;
DAC override/read-search/FOWNER are absent. Directory mode0777 ->0500 is effective:
owned-canary unlink errno13, three exact native writer-path unlinkat EACCES calls
from verified daemon task IDs66/65. No fixture replacement/unlink/write of native
lock/transcript paths occurs; only directory mode and own canary/witness change.

Native archive removes root from loaded/list, unarchive returns notLoaded. Old
object(device86,inode603648) then has zero kernel locks, link count2 and original
path still present. Same-ID resume completes another turn under the same daemon
PID/birth/boot/executable and coordinator. It locks the SAME object. Both new and
OLD proofs report current. This directly refutes uninterrupted-acquisition
identity: pinning prevents inode recycling, but cannot prevent relocking an
existing file after native cleanup fails. Normal directory permissions observed
later cannot prove that no prior failure/reacquisition occurred. Tracking only
observed unlocks cannot cover an unobserved gap.

Mode0777 restored in finally, canary removed, daemon stop0, exact owned updater
terminated by pidfd, audited command0 and container removal confirmed. Replay
passes as a counterexample investigation, not a lifecycle acceptance test.

## Other proof boundaries

- Native acquire/drop serialize under the coordination lock. Drop closes the
  writer before removal; removal failure is logged, not fatal. Acquire opens an
  existing path without truncation and locks it. Stale cleanup also continues
  after removal errors. Coordination prevents concurrent namespace races among
  cooperating participants, but supplies no acquisition serial number.
- Linux helper combines global FLOCK row, peer FD lock row, boot/start/executable
  checks for current ownership. These attest a present holder, not uninterrupted
  lifetime. Probe opens existing objects read-only and takes a nonblocking advisory
  coordinator lock; capture alone publishes hardlinks. Probe does not create or
  repair missing native paths. Read-only here still includes temporary lock
  contention and ordinary filesystem read effects.
- The eight negative cases in proof3 run BEFORE unload. They do not establish
  equivalent refusal for revoked states. `inspect_writer`'s revoked branch does
  not validate peer boot/birth/executable at all; it can classify an unlinked,
  unlocked witness revoked with corrupted peer metadata. Also the same-object
  current branch does not reject extra witness links. Private record integrity,
  agent/runtime binding, parent-directory/UID/mode validation and durable witness
  lifetime are not a product contract. Final-component O_NOFOLLOW and selected
  directory checks alone do not establish an immutable full path/record chain.
  A coordinated record+witness substitution is outside the eight tests.
- No safe cleanup/GC rule is demonstrated for retained witnesses while old End
  callbacks can still possess authority. Removing a pin early destroys the
  assumed non-recycling property; retaining all pins indefinitely is not an
  established bounded design.
- Corrected phased evidence shows lazy Start on a new turn, including ordinary
  resume; replay-only resume need not emit Start. Loaded/list continuity is not
  runtime continuity. Preserve failed continuous/stability/controller oracles;
  their corrected interpretations are consistent with the actual traces.
- Session handlers await SessionEnd before live_thread.shutdown. Hook runner
  uses a new process session, bounded stdin/output wait, and Drop attempts process
  group kill on timeout/error/cancellation. Actual timeout evidence records End
  entry then no after-delay marker for both callbacks. This supports the tested
  Linux3s route only. Kill is best-effort, successful hooks explicitly preserve
  descendants, and abrupt parent death need not run Rust Drop. Parent-death,
  detached descendants, cancellation races and delayed/replayed invocation are
  not integrated immutable-binding proofs. End's supplied native ID/cwd/path and
  daemon parent are insufficient to select an old agent_id/runtime_id; looking up
  today's descriptor would grant old code new authority. No installed helper
  yet captures/revalidates exact old ownership or reserves stop time after a
  failed sync within the native deadline.
- Kernel `/proc/locks`, peer FD details and boot identity prove only this tested
  Linux arm64 route with visible process metadata. Restricted procfs, other lock
  semantics/filesystems and unavailable owner evidence must refuse. No macOS
  ownership/revocation implementation or native lifecycle acceptance is proved;
  the earlier amd64 audit failure remains unavailable, not waived.

## Decision

Manager's no-common-change conclusion is correct and now stronger: reject this
inode candidate, rather than treating ordinary success as pending confirmation.
Keep alive-owner rejection and fresh logical-writer/history guards. A revoked old
lease, even if eventually provable, cannot authorize writing an active logical
session. No neutral current/revoked/unknown implementation is authorized here.

A future substantial contract/support-boundary proposal needs a concrete stronger
native primitive or explicit fail-closed scope, immutable callback binding,
timeout/parent-death/cleanup proof and platform evidence, followed by independent
review and owner approval. There is no reason to draft or approve a speculative
interface now. TASK-011 and TASK-018 remain incomplete; TASK-012 may proceed under
its separate assignment. Root LICENSE and all original evidence are preserved.
