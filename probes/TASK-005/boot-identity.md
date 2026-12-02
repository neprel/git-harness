# TASK-005 OS boot ownership correction

Developer/1, 2026-11-27. Manager coordinated this narrow correction within TASK-005
under existing FEATURE-002 ownership requirements. TASK-003 acceptance/history and
all task dependencies remain unchanged.

The accepted guard combined hostname, uuid.getnode and boot time. With the isolated
minimal PATH, uuid.getnode used process-specific random fallback, so another real
process could not verify the parent's registration. Reproduce from works/:

```sh
uv run --locked python ../probes/TASK-005/boot-identity-repro.py
```

[Original-guard evidence](boot-identity-repro.json) records only comparisons and the
random-fallback flag; actual machine identifiers/runtime proof are not recorded.

The corrected version hashes a validated OS boot UUID, prefixes the proof with
`os-boot-v1:`, and caches it only for the current process. On macOS the actual
absolute `/usr/sbin/sysctl -n kern.bootsessionuuid` query was executed with a
bounded two-second timeout; two independent minimal-PATH Python processes agree.
[Fixed evidence](boot-identity-fixed.json) records comparisons, not proof values.

Linux reads `/proc/sys/kernel/random/boot_id`. The kernel documents boot_id as
constant after generation, unlike the per-read uuid entry. Source:
[Linux kernel sysctl documentation](https://www.kernel.org/doc/html/latest/admin-guide/sysctl/kernel.html#random).
Actual Linux execution is not claimed by this macOS run; parser/failure behavior
is isolated-test coverage and the real Linux branch remains for the hosted matrix.
Windows and other unverified platforms fail with uncertain ownership instead of
guessing a machine/boot identity. No Windows integration claim or dependency added.

Legacy random-node proof and malformed/unknown proof versions remain unknown;
they cannot authorize replacement or signaling. A valid different boot is stale.
PID creation time and runtime identity remain required. Missing/unparseable/nil
UUID or unavailable OS source fails closed. No PID/native-ID-only fallback exists.

Independent regressions are in works/tests/unit/test_boot_identity.py: minimal-PATH
parent/child equality and actual parent registration verification, foreign boot,
legacy/malformed proof, unsupported platform, and invalid/nil Linux source. Existing
PID-reuse tests remain in test_session.py, and TASK-005 worker tests verify real
cross-process registration/stop using the new proof. No native client or inference.

## Actual Linux follow-up

Owner-requested Docker verification now also confirms the actual Linux boot
source at product revision 3b5130b. See linux-verification.json and findings.md:
minimal-PATH parent/child equality, 43 focused boot/worker passes and 449 portable
passes on Linux aarch64/Python 3.12.12. Prior macOS evidence remains unchanged.
