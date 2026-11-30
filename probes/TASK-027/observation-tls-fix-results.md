# TASK-027 failed setup and TLS transfer correction

The manager-authorized single invocation of a95f685/d65dbb7a failed before the
audited controller started. [Original driver](observation-native-result/driver.json)
records capsule exit1, export0 and container_removed=true. The outer
native_execution_attempts=1 counts one capsule invocation. [Capsule](observation-native-result/capsule.json)
records PermissionError13 with no server counts or controller/trace files.
[Original reviewer stage assessment](observation-review/failed-setup.json)
independently establishes Native launches0/model requests0 from frozen control
flow. This is no delivery, eligibility, busy, history or ordering evidence.
The manager's single execution scope is consumed. No automatic retry occurred.

## Diagnosis and correction

The isolated Python-only [negative/positive reproduction](observation-tls-copy-check-r1/report.json)
shows Docker cp retains hostUID501/GID20 on the private0700 TLS directory.
The capsule runs as UID0 with DAC_OVERRIDE dropped, so SSLContext.load_cert_chain
raises PermissionError13 while traversing that directory. The original capsule
does not include a traceback; this reproduction establishes the same transfer's
failure independently, rather than inventing the original failing syscall.

The only launcher correction packages TLS in a private tar and extracts it with
--no-same-owner as the current container user. No added capabilities, chmod
weakening, account/policy/TLS exemption, model budget or product change.
[Actual corrected launcher helper check](observation-tls-transfer-fixed/report.json)
uses the same image/capability limits and compares the old failed copy against
the new successful SSL load. Corrected directory/key are UID0 with modes0700/0600.
No key/certificate bytes are retained. All private test containers were removed.
The first reproduction's stat-error evidence is preserved separately in
[initial diagnostic report](observation-tls-copy-check/report.json).

## Verification and new review gate

- [19 preparation tests](observation-tls-fix-fakes.log) pass on macOS.
- [Changed-script Ruff](observation-tls-fix-lint.log) passes.
- The actual Python-only transfer helper runs on the pinned Linux ARM image;
  [commands and removal](observation-tls-transfer-fixed/commands.json) are retained.
- Accepted837f819 wheel80d3c51 and all95 runtime hashes remain unchanged. Existing
  product Linux2724, distribution29 and clean-wheel190 checks remain applicable;
  they were not repeated for a test-fixture-only transfer correction.

New [manifest](observation-manifest.json) SHA256
`98243dd38cbacb66418cb7bd2571b79852a42530ea1e92756b51e93271f9018e`
freezes17 source/support/check inputs. The added input is the Python-only TLS
copy regression driver. Capsule/controller/fixture/native request and consent
bounds are unchanged. [Updated preflight](observation-preflight.md) requires
original reviewer assessment and NEW manager single-run authorization, with a
fresh result destination, before any second native invocation.

Known direct automatic cleanup remains unimplemented. TASK-027 stays assigned
and incomplete; no capabilities or acceptance claims change.
