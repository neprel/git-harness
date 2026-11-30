# TASK-027 health preflight P1 correction

The original reviewer returned e176c0a for its legacy HEAD handler accepting the
OAuth hostname outside the declared matrix. The verified-TLS counterexample and
original review remain in [health preflight review](observation-review/health-preflight-review.md).

Normal.do_HEAD now requires the API Host before checking the existing root path
and two-request budget. No route, product, capability, TLS or request-budget
expansion. The OAuth hostname serves only its one exact GET health pair.

New real verified-TLS HEAD regressions exercise both SAN/Host combinations:
api.anthropic.com succeeds with head_count1; platform.claude.com returns404,
head_count0 and the unexpected-request marker. [29macOS checks](observation-health-host-fakes.log)
and [29exact-image Linux checks](observation-health-host-fake-linux/fakes.log)
pass. [Linux report](observation-health-host-fake-linux/report.json) records
Native0 and removal. [Ruff](observation-health-host-lint.log) passes. The Linux
evidence destination changed solely to preserve earlier cohorts.

New [manifest](observation-manifest.json) SHA256
`cf1e2addbd6a2340c8653997b943ecf100ab6916288994fea08644595f9cb38a`
freezes17 inputs; accepted837f819/wheel80d3c51/95 runtime files and all three
partial native bundles remain unchanged. Return to the original reviewer before
NEW manager authorization for fresh observation-native-result-r3. No Native or
model invocation occurred in this correction. Known direct finalizer remains
absent; TASK-027 stays assigned and incomplete.
