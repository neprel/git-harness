# Owner-approved existing tmux update and ordinary audited result

Owner approval is persisted at4e41671bb99e157e052435dd4475f8a8009fb2d2.
Exact independently reviewed Docker patch439f287e is applied without index use.
Pinned base, product code/wheel, libc, audit, confinement and final-status predicate
are unchanged. No source build, extra build dependencies or owner-native state.

## Actual solver, acquisition and installation

Acquisition-only private container starts /bin/sleep, then apt metadata/download/
installation only; no coding client executes with network access. Solver adds
only libjemalloc2 5.3.0-1 and upgrades only tmux3.3a-3→3.5a-2~bpo12+1;0remove,
27notupgraded. It exactly matches the owner's approved scope. Archive downloads
are hash-verified against reviewed bdbb9fc6/866eba76 before installation.

Post-install full dpkg before/after comparison confirms precisely those two
changes and unchanged libc. Actual /usr/bin/tmux SHA256
39de92fa68e576958c7dcc12e29998dcf7792088e1c0245e32da9b9d23729bf9 matches
the reviewed ELF. Actual ldd resolves libjemalloc and existing libraries, with no
libutempter/no missing library. Old libutempter remains installed but unused by
tmux; no unrelated autoremove. See solver-scope.json, apt-*.log,
apt-download-sha256.json and installed.json. No scope difference required a stop.

The exact approved Dockerfile is copied into the controlled candidate, apt
archives/lists and task acquisition receipts cleaned. Commit produces private
image94b263deeec48cff480ce80f5d5ef92f808fa8490a4f1ab2b1b92d19834a435b;
acquisition container is removed. This is a controlled offline derivative of the
same R1 harness acquisition, not a new latest resolution or fresh foundation/
hosted gate. acquisition-image.json preserves parent/config restoration command.

## One ordinary Python child under unchanged existing audit

Reuses the existing private ordinary tmux child control, selecting only its
existing-audit branch. Uses run_audited_client, including existing positive audit
control, same syscall filter, network-none confinement and verify_isolation.
The ordinary diagnostic's existing2s observation/8s root bound is unchanged;
no native-case deadline or new wait framework is introduced.

One run passes: child PID21 alive/blank→dead1/explicit status0/signalblank.
Actual tmux final status, not helper/kernel shortcut, is required. Loopback works;
child IPv4/IPv6/DNS probes each deny with errno101. Audited controller returns0,
stderr empty. Source436/installed111 hashes match exactly; coding-client calls0.
The private child/tmux server and container are cleaned. See ordinary-result.json,
ordinary-control.log and ordinary-files/report.json/existing_audit/result.json.
This supports the tested prerequisite/artifact; it does not retrospectively prove
the historical libutempter signal-loss window or pass a native gate.

## Exact candidate and remaining minimal native plan, pending coordination

Source manifest04e33dfa352ea8a6bbfb1eb9c88cdc3271f99f57330f1981e611435642b8af3e;
scripts eb07d1ec8492774dad768fd660b028b8fb4e25833a788e562e9b581a951c122a.
Installed wheel aa71ea03 unchanged; exact111 hashes are in source.json. Existing
Claude diagnostic entry3846583b is byte-identical to its already compiled/data-
tested predecessor. run_candidate.py preserves original confinement/selections.
No extra matrix/testing is proposed.

After manager coordination, run once serially:

1. Original full three-case Claude selection with existing scoped capture; require
   explicit final tmux0 and retain raw pending/final/PID/birth/Core/helper facts.
2. Held original shared cycle candidate gate, only if no concrete failure or
   missing boundary occurs in Claude.

Prior Agy2P remains scoped to unchanged Agy/View/Renderer files. No Agy repetition
or separate Codex/OpenCode/Pi run proposed. Same original R1 clients remain, with
no app allowlist fallback. New passes cannot reconstruct the old incomplete runs.
Stop/report a concrete failure/missing boundary before further edits/runs. Keep
normal0, signal/nonzero refusal, unbounded existing error/cancellation semantics,
destination audit and deny verification. No owner clients, paid inference, index,
push, hosted dispatch or publication. TASK-044 stays work/incomplete. Root LICENSE
is preserved and all current task containers are removed.
