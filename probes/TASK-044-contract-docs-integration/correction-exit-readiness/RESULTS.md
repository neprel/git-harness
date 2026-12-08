# Final-status readiness correction: scoped result and missing reap boundary

TASK-044 stays work/incomplete. Native work stopped; cycle held/not run. No index,
push, hosted dispatch or publication. Historical results/raw evidence are intact.

Source manifest3b905b1495fea9bcb0788559469698a422c6974c2ec2f2b7a0cb1c9142d337ff;
scripts08eb4222e71ff8741da9d7862b094c6a44b2e877d2a07aaa39ff8bd375c156b7.
Exact image dcad5a3f3c6d5a79a963bd0027660e50f0f3246f9d62c4d23a49a6ec4f8d7113,
installed wheel aa71ea03 unchanged. source.json/scripts.json carry full hashes.
The offline derivation retains original R1 acquisition; no fresh latest/hosted
claim. See PLAN.md for the manager's explicit no-new-deadline clarification.

## Correction and ordinary-data checks

Both ordinary exit loops and inherited import distinguish descriptor closure
from wait-status readiness. Only explicit normal0/no signal passes. Blank status
and signal remain pending; nonzero/named signal/malformed/missing fields fail.
Existing 0.15s sleep positions are retained. Actual remaining/error/cancellation
guards apply, with no total deadline added and no fabricated exhaustion test.
The same query preserves trailing fields and bounded raw stdout.

Focused60P (38new), shared-user184P, task-only capture18P; Ruff/format/whitespace
pass. Private prepare verifies436 source/111 installed hashes and compiles the
diagnostic without native calls. Prior Agy2P remains evidence for its unchanged
View/Renderer/Agy files; it is not rerun. No product Claude/Agy code changes.

## Coordinated original Claude selection: interrupted/incomplete

The original full three-case selection is started once. Its first ordinary fresh
case reaches normal exit, but does not obtain a final tmux status. New capture
retains exact stdout `35\t1\t\t0\t3\t120\t40\t34\t\n`: pane35 dead1,
status blank and named signal blank, including the final empty field. The
predicate correctly stays pending. No blank/helper0 result is accepted.

Outer Core35/birth1796729834.06 records SystemExit0 after helper/native0 and clean
original-receipt finalization. Subsequent verified /proc observation finds that
same Core35 is a zombie, parent34(tmux server). Core's TracerPid=0; tmux34's
TracerPid=27. Kernel /proc/35/stat field52 is0. This retains a normal kernel exit
word but does not establish that tmux reaped it or set PANE_STATUSREADY.
No final tmux status is retained, so this is not an accepted normal exit.

Audit tracer27/birth1796729833.96 is the original strace child of runner10.
Its retained status snapshot is R, while separately read wchan is do_wait;
these sequential observations are not an atomic stopped-event proof. Original
audit filter is connect/sendto/sendmsg/sendmmsg, with s0 and qq; it does not
include wait4/waitid/ptrace syscall events. A bounded existing trace snapshot has
5092864 prefix bytes/hash8ac3b1aa…, with unchanged final65536 bytes retained as
claude-audit-tail.bin (hash57add379…). Marker counts SIGCHLD3696/CLD_EXITED1848
are substring counts, not independent event totals. Zero wait/ptrace markers in
this filter cannot establish absence of such operations or a held ptrace event.
No extra monitor, filter or diagnostic native run is introduced.

Read-only repository audit: native_isolation._run_traced starts this strace via
Processes.capture, waits for tracer root completion, then closes the owned group
and checks the captured network audit. Processes.capture uses Popen.wait; it
does not itself implement ptrace-event forwarding or waitpid for tmux's child.
Its existing cleanup sends TERM/KILL only after root return/interruption. The
captured parent/tracer relation identifies the smallest missing audit/reap
boundary, but does not prove which strace/tmux signal/wait handling caused it.
No product change, status shortcut or new timeout follows from these facts.

Manager confirmed this missing boundary and authorized only verified owned
cleanup. Exact controller30/birth1796729833.96 and runner10/birth1796729832.97
are verified by parent/argv before SIGINT, preventing later native cases. This
diagnostic interruption is not an operation timeout or normal exit. Pytest ends
exit2/no completed tests after242.04s; no Channels/imported/cycle case starts.
The aggregate JUnit-derived report contains one interrupted testcase placeholder
with no failure/error count; exit2 and the explicit interruption govern its meaning,
not a pass inferred from those zero counts.
The launcher exports separate helper/Core/pane records and removes the native
container. All metadata-copy/prepare/native containers are removed.

See claude-pending-facts.json, claude-audit-facts.json, claude-interruption.json,
claude-result.json and raw JSONL/log/report. Raw upstream Debian/tmux source and
prior capture bytes remain under their original assessment paths. Root LICENSE
remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
Independent audit-boundary assessment is required before another source edit or
native operation; no claim of local/hosted completion is made.
