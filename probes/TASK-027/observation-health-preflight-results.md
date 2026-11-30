# TASK-027 normal connectivity fixture correction

Preparation only under the manager's minimum health-matrix scope. No Native or
model execution occurred during this correction. The r2 actual rejected GET path
remains unknown; this change does not reclassify its missing request record.

## Exact source chain and matrix

Retained pin2.1.295/cfb9dc13, inspected without starting the image:

- [Mode selection](static-observation-origin-mode.json), offset206313300:
  s returns prod for this pin.
- [Default configuration](static-observation-origin-config.json), offset206314700:
  BASE_API_URL is https://api.anthropic.com; TOKEN_URL is
  https://platform.claude.com/v1/oauth/token.
- [cn selection](static-observation-origin-selection.json), offset206316900:
  prod selects that configuration; custom OAuth URL/client overrides exist but
  are absent from the fixture's fresh allowlisted environment.
- [Connectivity function](static-observation-connectivity-check.json),
  offset244100600: two concurrent GETs, normal transport, status200 required,
  response bodies cancelled. No login/policy exemption or internal switch.

| Method | Host | Exact path | Maximum | Fixed reply |
| --- | --- | --- | --- | --- |
| GET | api.anthropic.com | /api/hello |1|200 synthetic status object |
| GET | platform.claude.com | /v1/oauth/hello |1|200 synthetic status object |

All prior rollout/policy/model budgets remain unchanged. Wrong-host combinations,
other paths and duplicate health calls reject. The auth origin serves only its
single health pair; no authorize/token/account routes or grants are implemented.

Both hostnames map to private loopback in Docker only; the ephemeral certificate
has both exact SANs. NODE_EXTRA_CA_CERTS retains normal chain/hostname validation.
NO_PROXY includes both canonical hosts. No host DNS/CA/account/configuration
changes. TLS transfer still extracts as the current container user, retaining
private0700 directory/0600 key and the same dropped capabilities.

Fixture rejections still stop the run. New rejected-http.json contains at most4
entries: method at most16 characters, parsed path at most256 characters, fixed
reason/status. Query/fragment, authorization headers and body are excluded. No
forwarding, broader allowlist or automatic retry is added.

## Checks and frozen review gate

[27macOS checks](observation-health-fakes-initial.log) and
[27exact-image Linux checks](observation-health-fake-linux/fakes.log) pass. They
include both TLS hostnames, exact health pairs and duplicate limits, wrong-host/
path combinations, TLS hostname mismatch refusal, bounded secret-free rejected
paths, actual isolated-import regression and Python PTY/current-screen checks.
[Linux report](observation-health-fake-linux/report.json) records Native0 and
container removal; its real Python audit/EOF positive controls are retained.
[Ruff](observation-health-lint.log) passes. Source-inspection containers were
unstarted and removed. Existing product checks were not repeated for probe-only
fixture changes; accepted837f819/wheel80d3c51/95 runtime hashes remain unchanged.

New [manifest](observation-manifest.json) SHA256
`ac8ef33dac99318f514f671590c5b36d344a787fb0ce68f5036c209cccd7ddc1`
freezes17 inputs. [Updated exact preflight](observation-preflight.md) awaits
original reviewer assessment, then a NEW manager single-run scope for fresh
observation-native-result-r3. No such native run has occurred. The prior three
partial bundles remain unchanged; direct cleanup/task/capability acceptance is
not implied.
