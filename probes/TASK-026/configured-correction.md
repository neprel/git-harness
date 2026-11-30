# TASK-026 CURRENT launch configured send; R1/R2 correction and finite preflight

Initial10ea5dac is rejected by original review16f0ceab. Native executions0.
Original exact source, reviewer reproduction and initial passing-but-insufficient
2984-platform checks/package are preserved in configured-r0-* artifacts. No
Native acceptance or scope was activated. Intermediatead05b6e3 and configured-r1a-*
records preserve the finite-length correction before the additional header/trailer
EOF counterexample. Final corrected product is9a6f3baa (includesad05b6e3).

## Scope and implementation

Proof8ed8ed39/PASS5fec08d0 establishes normal Native TUI CURRENT model config in
SendUserCascadeMessage field5 and its scoped EMPTY response/backend error ordering.
Adapter now resolves CURRENT verified status model.id through the same process's
owned loopback Native catalog. Only its unique enabled non-alias native enum and
model_name enter the request; there is no prior/source model, slug derivation,
fall back, calibration/inference prerequisite, new common/public interface,
dependency/process/service or live database rewrite. History-model constructor
utilities are removed. Imported DB and portable records contain no model choice.
The legacy recipient/content receipt helper remains separately qualified historical
code; the adapter uses configured native send, not a terminal/legacy fallback.

Catalog failure/change before SEND is definite unavailable. Actual SEND request
start without a complete current native success is uncertain/no retry. All phases
share the existing caller budget and original owner/current model checks. Direct
stdlib HTTPConnection uses the owned literal loopback address, in-memory current
CSRF only, exact method allowlist/protobuf, no proxy/redirect/retry. It reuses the
existing OpenCode exact-owned-socket deadline timer pattern, cancelling/joining
that per-request timer and closing the connection.

## Required corrections

R1: validate finite Content-Length and use an exact framed read; incomplete valid
protobuf catalog prevents SEND, incomplete nonzero-declared/empty-EOF ACK is
uncertain. Reject duplicate/conflicting/unsupported framing. A further real socket
counterexample showed stdlib accepts EOF before the header terminator or final
zero-chunk trailer. The narrow response file-line guard rejects those premature
EOFs without adding another transport framework. Original replay remains failing
on10ea5dac; replay of the same cases on corrected source passes. Real sockets
cover incomplete catalog/ACK/header/trailer and total slow-header/body deadlines.
Original reviewer independently tested valid empty Content-Length0 and valid empty
chunked+trailer positive controls. No echo is manufactured from an empty response.

R2: ModelOrAlias model1/alias2 share oneof0. Any alias presence, including alias0,
refuses; both model+alias0 wire orders prevent SEND. No enum fallback from an
ambiguous oneof. Disabled/duplicate/missing/old/failed catalogs also prevent SEND.

## Exact final verification

-2990 portable macOS/89.92%/96.32s ([log](configured-r1b-macos.log)) and2990
 Linux ARM/90.06%/114.46s ([report](configured-r1b-linux.json));12 native deselected,
 no skips. All QA containers removed/absence verified, no Native binary copied.
-139 focused Mac+Linux PASS, including actual TCP regressions, unchanged inactive
 candidate/index preservation and actual installed argv/preparation
 ([Mac](configured-r1b-focused.log),[Linux](configured-preparation.json)).
- Ruff/format261 source/tests PASS; build/exact106 source bytes in wheel+sdist,
 import/public caps EMPTY PASS ([package](configured-r1b-package.json));29 clean
 installed distribution checks PASS ([log](configured-r1b-distribution.log)).
- Wheel5d7288af8bdc819b07100bf299bbbc3938f986219067b921df4312c83160c216;
 sdist6664f73d9b737c2ddd0cf76c9db9aa2825bb4a4a215ec7c6b1f60e31c832e435
 under `/tmp/task026-configured-r1b-dist/`. No user install/publication.
- Full QA441-input manifestbba5e6e018914b8a7bf616cbdb36a340a6878a6a1d95d6615f8f2f3e9ae6b2f4.
 Final477-input case manifest ed52244ae17998a86f89534e36221c0fdd4cbff8c0a2791ab4e52ba59c0451c6.
 All current frozen inputs match. Includes owner-clarified FEATURE-005/CHANGE-010.
- [Original reproduction](configured-r0-reproduction.json) retains both defects;
 [corrected replay](configured-r1b-reproduction.json) binds corrected native.py SHA
 and confirms both false-admission/alias-acceptance findings closed locally.

[Proposed installed gate](configured-preflight.md): no-model normal first TUI A,
ONE read-only owned catalog read to choose an actual advertised distinct same-base
B, old owner dead, product bare model-free import into preserved empty index,
receiving TUI explicitly B/current Core+status, installed configured send from
other HOME, ONE strict fixed-local Main/context/Unicode reply/read4/prefix/current
fully-idle Stop and actual Native executor B readback. Same ONE45/60/85 capsule,
TWO sequential TUIs, audit/export/cleanup. No guessed B or calibration; unavailable
catalog/alternate fails before the second launch. Correct new native user kind
must be observed, not inferred from the old external USER101 route.

Live HTTP/1 Connect/catalog/current changed-model receiving behavior remains
unverified. Old busy/draft/101 observations do not automatically transfer to the
new configured path. No public writer/capability/recovery/reuse/lifecycle/full
TASK-026 claim. Original exact R1/R2/component/preflight re-review and a new exact
manager finite binding precede any Native execution. Root owner AGENTS/LICENSE
edits and all past cases remain unchanged; no active Native scope.
