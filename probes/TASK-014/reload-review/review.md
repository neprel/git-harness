# TASK-014 independent negative reload assessment

Reviewer reviewer/1, 2026-11-28. Exact checkpoint
3c88622d4b39f6ade10fab6cce3be57e56b4ff19. Verdict: qualified negative diagnostic
independently verified. Old captured Pi API getter does not reliably invalidate
across reload in pinned0.80.6. No lifecycle, admission, owner/writer, adapter or
full-task acceptance. TASK-014 remains assigned/incomplete.

Read current task/findings, FEATURE-010 and applicable lifecycle/isolation rules,
controller/extension/generator/exact script, retained failed reports and packaged
JS/source. Private untracked history.py is excluded: snapshot image/source is
71f4d2/a65334f and contains no such WIP. No product code or portable suite claim
is part of this probe-only review.

## Provenance and reproduction

`verify-provenance.py` checks immutable script/driver digests, embedded controller
and recorder equality, all165 packaged root JS digests, upstream source Git-blob/
SHA256 manifests and the exact reviewed audit foundation in image sourcea65334f.
It checks independent replay driver metadata against original diagnostic metadata.
[provenance.json](provenance.json). This validates retained provenance; official
package provisioning/SRI relationship is recorded by the earlier immutable chain,
not a new independent binary rebuild. Native Node22.19.0, entry and ARM addon
digests are checked inside the actual script. Root JS digests are checked before
and after each invocation, and modules are not patched.

Exported exact3c88622 with git archive to `/tmp/git-harness-review-pi-3c88622`.
From that snapshot's works/ independently ran:

```
uv run --locked python ../probes/TASK-014/run-native-probe.py native-reload-diagnostic-exact.py /tmp/git-harness-review-pi-reload
```

Use an unused output directory. [Raw independent replay](replay/) has the exact
submitted script SHA256b23dbe842fc82e87b50554c41ddd836bb8df2179add009a4c70bc2f3fb1feab6,
driver digest, sourcea65334f, image71f4d26ace0d143ebcf215e6f4721783cfb5abfe5755c9f2fe1f6b8b47b7cb50,
no mounts, network none and final container removal. Run verification from
repository works/ with `uv run --locked python ../probes/TASK-014/reload-review/verify-provenance.py`.

## Independent observations

The normal native project dialog is answered by selecting the visible generated
workspace's “Trust (this session only)” through PTY input; no trust state/flag or
native policy is injected. One real TUI process/birth reaches startup A1, new B,
resume A2, reload A3 and quit. Four factory UUIDs differ; A1/A2/A3 native session
IDs match, B differs. All current getter checks succeed. The same-ID assertion is
based on native session manager values, not a registration label.

Three genuine old shutdown handlers capture original epoch/PID/birth/session/file
before the gate. Gates contain release text only. They call their captured
factory parameter `pi.getSessionName()` after replacement/reload:

| Captured factory | Later state | Threw | Native stale error |
|---|---|---|---|
| A1 startup | A2 resumed | true | true |
| B new | A2 resumed | true | true |
| A2 resumed | A3 reloaded | false | false |

All gates released, matching the independently read event sequence. The third
result is not merely an unexpected error string: there was no exception. It
disproves using this getter's success as proof that the captured extension epoch
is still current. Replaying the exact diagnostic did not falsify that conclusion.
No stale send or other side-effect API was invoked.

Packaged loader.js getSessionName calls runtime.assertActive before delegation.
The runtime checks its captured staleMessage; invalidate sets it. Matching
source AgentSession.dispose invalidates its extension runner, whereas the
inspected reload path emits old shutdown, reloads resources, rebuilds the runner
and emits a new start without first invalidating the old one. The native result
is consistent with that source distinction. Error wording mentioning reload is
not a guarantee that the inspected path executes invalidation.

Independent TUI exits0, no forced kill. Exactly two fixed provider calls, zero
rejects. Final port37537 is recorded and present in actual child network trace,
so the assertion skipped by the original failing lifecycle run now executes.
Actual external IPv4/IPv6/DNS denial and positive grandchild capture precede each
native invocation through the unchanged reviewed audit helper. The Linux arm64
container uses private HOME/PID/network, no mounts, bounded CPU/memory/PIDs,
no-new-privileges and only SYS_PTRACE. All165 JS digests verify; container removed.
No paid inference, user state, global config or product/common changes.

## Decision and limits

Preserve native-lifecycle and native-lifecycle2 as failed, with their trust-wait
and stale-oracle failures respectively. The new successful diagnostic proves an
expected negative boundary; it does not retroactively complete their skipped
assertions or turn them into native acceptance.

Do not use read-only guard success as per-extension reload authority, infer old
owner from a current descriptor, or use it to permit replacement/stop of a newer
owner. This test does not prove backend/writer death, exclusive access, callback
origin authentication, a bounded integrated shutdown, native socket lifecycle,
delivery receipt or installed integration. Replacement refusal in these two
cases does not prove every fork/replacement/cancellation path. No macOS/Windows
behavior is established by this Linux ARM observation. Public void sendUserMessage
still has no correlated admission proof from this diagnostic.

No correction is needed to the qualified negative evidence. Further private
history/receipt work follows its separate assignment; it cannot weaken lifecycle
requirements or shared guards. Root LICENSE and all original evidence preserved.
