# TASK-013 remaining scope trace

Reviewer/1 source-only response to manager afterfbb2a39.

FEATURE-011 R8 requires the native acceptance matrix on provisioned Linux runners;
macOS native verification is required before advertising macOS support. R7 calls
local macOS smoke optional/not required for CI or release and says not to launch
native clients where isolation cannot be enforced, documenting that limitation.
FEATURE-009 R2 requires exact version/OS/feature evidence and explicit unsupported
features. Therefore an additional Darwin native campaign is NOT a prerequisite
for accepting a clearly limited Linux OpenCode adapter. Do not claim macOS support
from portable macOS tests. Earlier broad 'Mac/full013 open' notes are historical
unfinished-product scope, not a new adapter acceptance condition.

All12 native routes/round trips are explicit TASK-015 acceptance items; that task
depends on TASK-013. TASK-018 owns hosted CI/native suite/release integration gates.
Those cannot be made prerequisites of TASK-013 simply by repeating global release
requirements. A Linux adapter acceptance does not accept TASK-015/018 or release.

Before full TASK-013 submission, reconcile its OWN explicit acceptance checklist
against the existing independently assessed lifecycle, root-family, public queued
send, config/nested loading, same-backend/restore/cold history and resume evidence.
No new experiment is justified merely by an unchecked Markdown box; cite the
already verified exact snapshots and note subsequent relevant source changes.
Current cold component is verified as qualified in native-assessment.md.

One explicit task deliverable needs an exact disposition: TASK-013 says 'Add the
pinned native acceptance tests for this harness'. Current works/tests/native has
only test_pinned_version.py and acceptance.json clients={}, while actual adapter
oracles remain in probes. Version-only native checks do not satisfy that criterion.
Reuse the existing verified cases for durable harness tests in works as needed;
this is not permission for another campaign or an audit/security framework. Keep
hosted wiring/all-client/all-route gates with their assigned integration tasks.
Manager should assign that narrow remaining deliverable rather than treating
Darwin/all12routes as this adapter's blocker. Source-only scope conclusion, not
acceptance of an unsubmitted complete task or a requirement change.

Also correct the specific stale configuration.md statements identified in
native-assessment.md; README/history already describe the new bounded cold path.
No runtime dependency, new profile fields, inference or public operation is needed.

## Authorized promotion source coordination

Manager authorized smallest promotion, developer proposed --suite adapter and
acceptance_nodes(include_routes=False), with defaultTrue retaining strict release
acceptance. Existing acceptance helper requires12 case entries plus3 incoming
routes, so a separate explicit adapter selection avoids inventing TASK-015 as an
adapter prerequisite. Proposal is consistent with that existing test-only contract;
keep normal acceptance/release path strict and verify missing routes still fail.
No other client or route may be marked complete. No runtime API is affected.

Map OpenCode cases to actual promoted native tests, reusing assessed controllers
for plugin loading/registration/check/nested lifecycle, root-family retirement,
idle/busy delivery, cleanup and run/history continuity. History has no separate
CASES key today: the run_resume test mapping may include the actual verified
official import/export/cold resume cases; no need to expand global case schemas.
Several keys may point to the same test when that test actually verifies each
behavior. Document shell discover unsupported separately from verified native
project-plugin discovery; do not fake Harness.discover support.

Promoted tests must exercise the current tested product/wheel, not silently run
a frozen old product archive or read a passing report as their oracle. Keep the
existing manifest/hash/provisioning/isolation/audit/mock provider preconditions.
No new framework, campaign, client pin/dependency or paid/real endpoint is needed.
Source checkpoint and focused dispatch/manifest tests can establish this limited
adaptation before deciding if any concrete native replay gap remains.

07f7b59 correctly updates stale configuration statements and separates Mac/native
routes from this Linux acceptance scope. Its executor map is not self-acceptance.
Cold evidence assessment is complete at713e09e; update the pending map entry when
preparing full submission. No further cold native proof is requested.
