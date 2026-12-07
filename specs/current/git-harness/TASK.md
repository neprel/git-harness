# Implementation graph

All 28 release tasks are independently accepted. TASK-016 was accepted at 890ce2b8
after publication of `git-harness 1.0.0`: exact-commit CI 47522825603 and
Release 47524966710 passed, and the public wheel/sdist and clean installation
were independently verified. The release tag `v1.0.0` points to
`fb58d681d99ea7d0ae147cf4567ad5671873393c`.

TASK-028 accepts Linux/macOS parity in its recorded pins and modes. CHANGE-010
and CHANGE-011 are synchronized and archived. Earlier evidence retains its
original scope; no universal native pairwise support claim is added.

Post-release TASK-029 is independently accepted at 18b15841: the
[CLI reference](../../../works/docs/cli.md) and related documentation were verified
against the code, actual parser/help and isolated tests;
no product behavior or release version changed in this documentation update.
TASK-030 is independently accepted at d616b43a for controlled Claude fixture
time and failure on known early Antigravity exit. The historical CI47775672633
inner cause remains unknown; the narrow native reproduction passed.
TASK-031 is independently accepted at 7b88223f for
waiting on the original Darwin worker exit without instantaneous ordering.
TASK-032 is independently accepted at 51e8a1a0 for an exited-tracer/stdio error
capture correction using the existing helper. Both historical Linux inner causes
remain unknown; healthy-controller waits are not claimed fixed. All 32 tasks are
done. TASK-033 is assigned to manager/1 for the owner-requested three consecutive
full CI passes on one unchanged reviewed commit, with reviewer/1 verification.
Candidate47800092025 failed. TASK-034 is independently accepted at
7ace28c1 for native Channels readiness and bounded actual-outcome/incomplete-phase
observations. Exact d308de76 passed CI47812149141 and CI47815309535 completely;
third CI47818605267 failed Mac Antigravity stop with exit5. The three-consecutive
goal remains incomplete. TASK-035 source8e3991de is independently accepted for
actual error-code observation only. TASK-036 is independently accepted at350e54b3
for existing-report recovery via the artifact directory, verified with ordinary
Docker payloads. Historical native causes remain unknown. Manager selects the
next coherent full CI candidate; a new three-pass series starts at0/3.
CI47830425859 failed Linux report writes with EACCES after all12 payload cases
passed; manager canceled remaining Mac. TASK-037 is independently accepted at
33f2b3da/sourceee52449f for existing-directory permissions and actual ordinary
Linux ownership controls. Recovered Mac Claude Channels testcase failed before
cancellation on original timer nonzero exit after normal native exit0; actual
timer status unretained. TASK-038 independently accepted at3971e50d/sourcec83e7c57
retains actual signed status through existing failure facts, preserving all
assertions. Manager selects next reviewed candidate at0/3;
native/root-cause claims stay qualified.
CI47839909697 failed Mac Channels original timer exit+6 after native0;
Linux hit existing110min job watchdog with OC controller-return incomplete.
TASK-039 independently accepted96405390 for ordinary-process lifecycle ordering
and reuse of existing tracer evidence. Owner approved fixture-only Claude0/6
conditional full End/cleanup/history proof. TASK-040 is independently accepted
at10cee78f/source48f719c5 for that correction and bounded OC same-marker cleanup
facts, with runtime/waits/audit unchanged. Manager selects next coherent reviewed
candidate; TASK-033 stays0/3.

Current completion checkpoint: owner-requested three-run series is3/3 on
exactcae85889c59e2ccaabb12f69ffacdea8e876bf2a. CI47918486902,47922774739 and
47926376114 each completed all13jobs successfully; full portable/native reports
independently verified. TASK-033 submitted to original reviewer/1 for formal
acceptance; no further implementation/CI/publication work is pending here.
Earlier paragraphs retain the prior failed candidate history.

Task dependency metadata is authoritative. This graph is a derived planning view. Use parallel work only in isolated checkouts.

```mermaid
graph TD
  A1["TASK-001: Verify harness interfaces and upstream history code"]
  A2["TASK-002: Create package and shared CLI contracts"]
  A3["TASK-003: Implement target and registration lifecycle"]
  A4["TASK-004: Implement shared delivery and tmux fallback"]
  A5["TASK-005: Implement worker process records and stop"]
  A6["TASK-006: Implement filesystem watcher"]
  A7["TASK-007: Implement timer"]
  A8["TASK-008: Implement canonical history storage"]
  A9["TASK-009: Implement sync and run core"]
  A10["TASK-010: Implement config and prime"]
  A11["TASK-011: Implement Codex adapter"]
  A12["TASK-012: Implement Claude adapter"]
  A13["TASK-013: Implement OpenCode adapter"]
  A14["TASK-014: Implement Pi adapter"]
  A15["TASK-015: Integrate lifecycle and cross-harness history"]
  A16["TASK-016: Prepare release candidate"]
  A29["TASK-029: Document implemented CLI"]
  A16 --> A29
  A30["TASK-030: Diagnose unstable CI checks"]
  A29 --> A30
  A31["TASK-031: Await original Darwin worker exit"]
  A30 --> A31
  A32["TASK-032: Diagnose Linux native waits"]
  A30 --> A32
  A31 --> A32
  A33["TASK-033: Repeat complete CI on unchanged commit"]
  A32 --> A33
  A34["TASK-034: Native readiness and interrupted progress"]
  A32 --> A34
  A35["TASK-035: Retain actual Antigravity stop error"]
  A34 --> A35
  A36["TASK-036: Verify interrupted Linux report recovery"]
  A34 --> A36
  A37["TASK-037: Correct Linux report write permissions"]
  A36 --> A37
  A38["TASK-038: Retain original Claude timer exit status"]
  A31 --> A38
  A39["TASK-039: Diagnose remaining lifecycle failures"]
  A32 --> A39
  A38 --> A39
  A40["TASK-040: Apply approved native verification correction"]
  A39 --> A40
  A17["TASK-017: Implement isolated test foundation"]
  A18["TASK-018: Implement GitHub CI and release workflows"]
  A19["TASK-019: Complete Git Harness rename"]
  A21["TASK-021: Assess native inode lease evidence"]
  A22["TASK-022: Assess exact activation contract"]
  A23["TASK-023: Implement optional activation ownership contract"]
  A24["TASK-024: Clean orphan watcher and timer processes"]
  A25["TASK-025: Correct Claude shutdown history environment"]
  A27["TASK-027: Complete Claude Channels primary delivery"]
  A26["TASK-026: Implement Antigravity CLI"]
  A1 --> A26
  A4 --> A26
  A9 --> A26
  A10 --> A26
  A17 --> A26
  A26 --> A15
  A12 --> A25
  A4 --> A27
  A10 --> A27
  A12 --> A27
  A17 --> A27
  A25 --> A27
  A27 --> A15
  A3 --> A24
  A5 --> A24
  A23 --> A24
  A3 --> A21
  A5 --> A21
  A9 --> A21
  A3 --> A22
  A9 --> A22
  A21 --> A22
  A3 --> A23
  A4 --> A23
  A5 --> A23
  A9 --> A23
  A22 --> A23
  A2 --> A19
  A17 --> A19
  A2 --> A17
  A17 --> A3
  A17 --> A18
  A18 --> A16
  A28["TASK-028: Native macOS parity and hosted verification"]
  A17 --> A28
  A18 --> A28
  A28 --> A16
  A1 --> A2
  A2 --> A3
  A3 --> A4
  A3 --> A5
  A4 --> A6
  A5 --> A6
  A4 --> A7
  A5 --> A7
  A2 --> A8
  A3 --> A8
  A4 --> A9
  A8 --> A9
  A3 --> A10
  A5 --> A10
  A1 --> A11
  A4 --> A11
  A9 --> A11
  A10 --> A11
  A1 --> A12
  A4 --> A12
  A9 --> A12
  A10 --> A12
  A1 --> A13
  A4 --> A13
  A9 --> A13
  A10 --> A13
  A23 --> A13
  A1 --> A14
  A4 --> A14
  A9 --> A14
  A10 --> A14
  A6 --> A15
  A7 --> A15
  A11 --> A15
  A12 --> A15
  A13 --> A15
  A14 --> A15
  A15 --> A16
```

## Strategy

Verify native contracts first. Define both common interfaces and all ten command modules before parallel implementation. Keep each harness implementation and its resources in one package. Implement registration and worker ownership before triggers. Implement history storage and run core before native adapters. Integrate and verify all routes before release. The manager may split tasks further without changing requirements.

Implement TASK-017 immediately after TASK-002. Run TASK-018 as soon as the test foundation is available; complete its native matrix as adapters become available. TASK-016 requires TASK-015 and TASK-018. Do not publish during implementation.

TASK-023 is independently accepted and supplies the owner-approved CHANGE-004
common foundation. TASK-013 is independently accepted for Linux OpenCode2.0.23;
CHANGE-006/007 are synchronized and archived. TASK-006 is independently accepted;
TASK-011 is independently accepted for pinned Linux ARM Codex0.165.0;
CHANGE-008 is synchronized and archived. TASK-012 is independently accepted
for pinned Linux ARM Claude2.1.295. TASK-014 is independently accepted434aad5 for Linux ARM Pi0.80.6.
TASK-027 is independently accepted75fd6ad for the explicitly enabled ordinary
Claude Channels TUI on Linux ARM2.1.295. Accepted TASK-012 covers the owned tmux
fallback. TASK-026 is independently accepted b358a54b for pinned Linux ARM64
Antigravity 1.5.20. TASK-015 is accepted in done/developer;
TASK-027 is accepted.
The owner excludes migration of internal development checkpointv2 tov3 for first
release; native cross-harness history transfer remains TASK-015 scope. Native capability claims
remain limited to actual verified platforms; all-route integration is TASK-015.

TASK-024 is accepted and CHANGE-005 is archived. The owner's own-log clarification
is in FEATURE-004 and TASK-006; that policy blocker is resolved. Task metadata remains authoritative. Accepted Antigravity requirements are in
current FEATURE-012; related TASK-015 integration and final TASK-016 release
are independently accepted. CHANGE-010 is archived. Its reviewed verification
refinement is owner-approved: twenty synthetic combinations plus
native per-adapter/all-five-cycle proofs, not twenty native pair runs. Local integration evidence does not establish hosted native or release support.
