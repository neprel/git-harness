# TASK050 reuse existing Agy progress on macOS

Developer/1 SOURCE-only proposal, separate from frozen headerCSI36f22f16. No run_native.py edit, test suite, process/Native/model/CI/index/owner action. Actual Mac pending case and cause remain UNKNOWN; last completed Pi plus a missing Agy report does not establish where the next case stopped.

## Concrete source chain

scripts/run_native.py476-488 enables progress_report for cycle and OpenCode on both supported OS, but Agy adapter/acceptance only when sys.platform==linux. The pre-pytest write targets the already requested final --report path, then the same path is passed via existing --native-progress-report. The outer runner already resolves/passes this report path into the confined inner runner.

Antigravity capsule.py80-94 reads that existing pytest option and forwards --progress-report only for checkpoint_only. Its exercise accepts linux/aarch64 and darwin/x86_64. The controller accepts the same argument without an OS condition and calls the existing writer at configure-primary, seed-primary, nested-checkpoint, prepare-receiver, receiving-checkpoint and controller-return. No native calls or payload export are added by enabling this argument.

write_incomplete_report already uses fixed allowed case/phase values and atomic replacement of the same report path. These records say incomplete and carry no test counts/exit/success. The final runner report replaces the stub on return. Invalid values/unwritable paths are handled by the current writer. Existing Darwin confinement defaults to allowing files and limits network; it introduces no report-path write denial. Workflow already supplies reports/macos-native-acceptance-antigravity.json and always uploads works/reports/macos-native-acceptance-*.json. No new artifact path or workflow change is needed. Source compatibility is not an actual Mac execution proof.

## Minimum proposed correction and controls

Remove only sys.platform==linux from the Agy branch of the progress_report condition. Keep client/suite/report gates, every controller/capsule/option/schema/writer, final result, command, timeout and workflow unchanged. Pure in-memory evaluation of the actual assignment AST versus an AST with only that operand removed covers48 combinations; exactly Darwin Agy adapter/acceptance with a report changes from disabled to enabled. Linux and other clients/suites/absent-report behavior stay identical. See AGY-MAC-PROGRESS-CONDITION-FACTS.json; no patched runner was executed or stored.

Add Darwin Agy acceptance and adapter rows to the existing test_native_incomplete_report.py parameterization that runs actual run_native.main with mocked pytest/isolation. Its existing interrupted/returned variants verify seed-before-pytest, resolved option forwarding, replacement by a controlled checkpoint, interruption retaining incomplete JSON without success fields, final counts replacing the stub, and safe provenance. Reuse the existing bounded replacement/privacy/unwritable-path/ordinary-interruption controls and focused lint. No new test process design or test tooling is proposed; these are existing homes. Freeze the exact runner/test delta for independent narrow review after manager grant, before any actual hosted run.

## Coverage limits

The existing first checkpoint-only case gets stage detail; the later delivery-only case does not receive --progress-report. If delivery later blocks, checkpoint controller-return can remain the last observation. It must not be reported as the current delivery phase or a completed test result. Removing the OS condition alone does not fix that separate coverage limit, and this proposal does not expand it.

Seeding occurs after isolation/imports/node selection, so an interruption earlier may still leave no report. Upload/finalization can also be incomplete. This proposal improves retained phase availability when the existing seed/checkpoints are reached, without claiming a cause for the previous6h platform cancellation or guaranteeing a report for every interruption. No retry, new runtime instrumentation or timeout change follows from these source facts.
