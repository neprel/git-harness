# OpenCode macOS Intel: two passed, two failed

Run46937766481 exact reviewed ready0bf87806c69d17483068f00dd7b4f174dbabdcd0
FAILURE:4 tests/2 passed/2 failures/0 errors/0 skips in101.84s. Preparation and
actual native test execution occurred. This is no full OpenCode/macOS acceptance.
Linux job was skipped under the selected direct-Mac condition, not newly tested.

Live run/head/artifact API and downloaded ZIP digest verified: artifact15639915011,
macos-opencode-1, ZIP SHA256 eea930ba9d319699629746c0ba9033fc4a81f121bd2f2f24d4cf698c6855fe76.
The only ZIP member macos-opencode.json is saved with report byte/hash provenance.
Raw job log is private0600,36901 bytes, SHA256
932261ce867bdc6d03e694d15f44273a971c5be4c57a873cd3678d4cd370850e.
No raw profile/history/provider contents or native process data is exported.

Actual report platform Darwin24.6.0/x86_64, OpenCode2.0.23 binary SHA256
ced055494689873e5fc805e993fe0f6d3ba7733c53a7acbf68a16ddb59ac54c7,
Node22.19.0 SHA256 8dfcb31593f4a20818bdf4484e025fe3a55602cf68a3028fad9bffc07acf5133.
Existing locked provisioning/current installed wheel/private sandbox/fixed local
provider were used. No developer Native invocation, retry or dispatch.

## Qualified passing scenarios

The exact four mapped nodes and two retained failing names establish that
root-family and send-queue/retirement passed. Their unchanged controller/wrapper
assertions cover initial viewed-grandchild root registration; same root/child/
root binding and trigger endpoints; unrelated-root retirement/timer cleanup;
fresh retired-root reentry; idle and busy admission; uncertain transition with
exactly one native API attempt; three actual inputs exactly once; and normal
TUI/server exits. No successful controller trace or expanded mode proof was
exported; these are the selected pinned scenario outcomes, not all OS parity.

## Failures and source-supported limits

- launch_configuration_and_nested_targets: bounded failure says KeyError at
  cases_controller.py153, called from242. That expression reads native directory
  and checks PID parentage; preceding wait guarantees a row containing pid, so
  missing directory is the source-supported candidate. The fixture's initial
  record uses context.location?.directory. Actual record/context value was not
  exported, so startup location timing/cause is not independently established.
  The first launch aborts before the remaining four-case chain can be claimed.
- cold_history_and_core_resume: bounded failure says psutil, last frames exe /
  guess_it / exe / _psosx.wrapper. Exact exception subtype/PID/caller is absent.
  Source has a global native_processes scan that calls each process's exe and
  catches only NoSuchProcess; protected Mac process inspection is a candidate,
  not an observed AccessDenied identity or confirmed exact call site. No product
  owner check may be weakened based on this incomplete evidence. Later cold
  preview/import/resume/receiving-context assertions are not claimed passed.

The report retains each bounded failure twice (file plus captured public summary);
there are TWO failing tests, not four. Observation list is empty, which is not
proof of missing native work. Bounds remain controller100/runner120 and job20min;
no deadline failure or need to widen them is shown by the retained facts.

## Next coordination

Original reviewer independently assesses this same artifact/source evidence.
Manager coordinates the next scoped source correction or demonstrated blocker;
no new run/retry is requested here. Preserve this FAIL and the qualified two
passes, Agy actual acceptance90245489, prior failures and root LICENSE.
TASK-028 remains WORK, remaining adapters/all-five Mac cycle pending; TASK-016 held.
