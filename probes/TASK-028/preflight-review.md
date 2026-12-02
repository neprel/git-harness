# TASK-028 Python-only hosted preflight source review — reviewer/1

Qualified SOURCE/CONTROLS PASS exact4a76722d8a92cf78de394e40cfa8ce2ce9dba7a3.
This is Python/data preflight readiness only, not native Mac parity or hosted
Intel execution evidence. TASK028 implementation/support criteria remain open.

Direct foundation workflow_dispatch selects exactly the standardfree macos-15-intel
Python job; it does not execute any harness or Node binary. Reusable Linux foundation
remains selected for CI push/PR, Release tag and importantly Release workflow_dispatch.
The discriminator checks BOTH workflow name and event, not event alone. GitHub's
[reusable-workflow context documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/reusing-workflow-configurations)
confirms caller-associated github context. Five caller/event controls pass.
[Independent deep comparison](review-preflight-scope.json) verifies all prior Linux
foundation steps/matrix/global fields are unchanged after reversing only the new
trigger/job/selectors. permissions remain contents:read, pins/uv unchanged.

The Mac step uses existing --node-only provisioning (data download/hash/extraction,
no Node/client invocation), then existing sandbox-exec --isolation-only execution.
Actual loopback plus child IPv4/IPv6/UDP-DNS denial must pass; timeout or available
network never counts as denial. Success report includes observed OS/CPU/release.
Failure exits4 with no successful report, missing upload is an error. Report export
occurs before native-test import only for isolation-only; current non-Linux native
client refusal and all client/platform capabilities remain unchanged. This is no
new product interface, security framework or Mac support claim.

Independent official [Node22.19 checksum file](https://nodejs.org/dist/v22.19.0/SHASUMS256.txt)
matched Darwinx64 archive SHA256
3cfed4795cd97277559763c5f56e711852d2cc2420bda1cea30c8aa9ac77ce0c.
The Node table AST is otherwise identical. run_native module AST reconstructs the
baseline after removing only platform import and optional isolation report block.
No native-test/audit/provisioning behavior is silently enabled or weakened.

[Independent81 focused Python checks](review-preflight-controls.log) PASS1.50s;
[Ruff check/format3](review-preflight-style.log) and [workflow lint](review-preflight-workflows.log)
PASS from isolated exact4a767 works/ with locked uv. Includes normal caller contexts,
reporting success/failure without native tests, old provisioning and audit/denial
controls. Executor's local DarwinARM Python isolation report is not independently
replayed here and is not hostedIntel/native evidence. No full suite, Native/client/
model, image/release build, push or workflow dispatch from reviewer.

## Owner-authorized source snapshot cleanup

Scope PASS exact5ba0ab9cfe6557e88bc387a9e689a2d485ab9a76, product/workflows same4a767.
[Independent names/scope check](review-cleanup-scope.json): exactly114 .rs under
probes/TASK011 and30 .asm underprobes/TASK026 deleted. Current tracked Rust/Assembly
sources are absent. Only other edit is TWO source links in ONE settings-source-check
report, normalized to immutable4a767 Git references; remaining report bytes match.
Deleted source contents were not read or recreated. Git history/licenses/reports
are retained; no current product/test/workflow dependency on those removed sources
was found. The81 source-control checks are self-contained works/. No cleanup test
or new gate is imposed. Initial review selector mistakenly expected two reports
rather than two links; corrected against actual file names, not a product finding.

No source/cleanup blocker to manager's ONE reviewed-head push and ONE explicit
Python-only hosted invocation. This verdict does not itself dispatch or authorize
unconfined clients. Actual hosted report must bind accepted head/workflow/event/OS/
CPU; no automatic retry or relaxed denial if infrastructure is unavailable.
Task028 real clients/functional matrix and Task016 release remain incomplete.
Owner AGENTS.md/LICENSE and peer changes preserved. No new publication, tag,
account, source implementation or extra approval framework from this review.
