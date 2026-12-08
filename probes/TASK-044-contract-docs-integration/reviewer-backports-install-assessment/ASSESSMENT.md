# TASK-044 installed tmux and ordinary audited control review

Reviewer reviewer/1. Scoped independent receipt verification, no task acceptance.
Source04e33dfa352ea8a6bbfb1eb9c88cdc3271f99f57330f1981e611435642b8af3e,
scripts eb07d1ec8492774dad768fd660b028b8fb4e25833a788e562e9b581a951c122a,
image94b263deeec48cff480ce80f5d5ef92f808fa8490a4f1ab2b1b92d19834a435b.
Owner dependency approval4e41671b is recorded; no new approval request.

Verdict: actual installation and ordinary control receipts support the approved
prerequisite correction, with no scope finding. Independently verified23 evidence
hashes,436 current source hashes,3 script hashes. Compared with prior source:
only Dockerfile.foundation changed;111 installed product hashes and wheel remain
unchanged. Applied Docker diff matches exact previously reviewed patch439f287e.

Independently copied dpkg status from NEVER STARTED containers of exact parent
and new images. Actual installed package comparison is exactly tmux upgrade
3.3a-3->3.5a-2~bpo12+1 plus new libjemalloc2 5.3.0-1; no removals or libc change.
Copied actual new /usr/bin/tmux equals reviewed ELF39de92fa. Thus earlier static
source/linkage conclusion applies to actual installed binary: affected utempter
path omitted. Executor ldd resolves all libraries, including jemalloc, without
utempter; no claim that tmux3.5a contains later upstream fa5f3cef. Solver and
install logs agree with actual package state and reviewed archive hashes.
Containers used for these independent metadata copies were removed without start.
Raw statuses, copied ELF and checks.json preserve independent verification.

Executor ordinary receipt demonstrates child21 alive/blank -> dead1/status0/
signalblank under run_audited_client, not helper/kernel inference. Inspected
control predicate requires exactly that final tmux status, controller return0
and retained source/installed/ELF checks. Existing run_audited_client still calls
verify_isolation, positive verify_audit and unchanged _run_traced. Independently
replayed existing audit_network parser against retained network trace: no rejected
destination. Recorded loopback connected, child IPv4/IPv6/DNS denial errno101,
stderr empty, coding-client calls0 and ordinary container removed. These are
reviewed executor receipts; reviewer did not repeat the ordinary execution.
Diagnostic2s/8s bounds remain limited to ordinary control, no native deadline.

Supports only tested arm64 controlled derivative using same prior native-client
acquisition. No fresh-foundation/latest/hosted/native gate claim and no historical
signal-window causal proof. Prior failures remain unchanged. Manager separately
coordinated original Claude3 diagnostic then conditional held cycle1; this review
neither repeats nor accepts those pending gates. Task stays work/incomplete.
No reviewer install/build/source/native/index/push/hosted/publication action.
LICENSE hash remains fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
