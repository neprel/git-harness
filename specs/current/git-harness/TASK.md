# Implementation graph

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
  A17["TASK-017: Implement isolated test foundation"]
  A18["TASK-018: Implement GitHub CI and release workflows"]
  A19["TASK-019: Complete Git Harness rename"]
  A21["TASK-021: Assess native inode lease evidence"]
  A22["TASK-022: Assess exact activation contract"]
  A23["TASK-023: Implement optional activation ownership contract"]
  A24["TASK-024: Clean orphan watcher and timer processes"]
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

Owner ordered TASK-019 before resuming TASK-003. After rename acceptance, all agents stop with handoffs for the owner's physical folder rename. Resume only on owner instruction. Existing task IDs and dependency metadata are unchanged. TASK-018 remains open for its full native gates.

Owner approved CHANGE-004 after independent TASK-022 design assessment. TASK-023
implements the optional common foundation first; existing adapters retain their
current behavior/capabilities until separately scoped native integration proves
the new contract. TASK-013/TASK-014 remain incomplete at preserved checkpoints.
This planning graph does not itself advertise native support or archive a change.

Owner requested manual system-wide stop cleanup. TASK-024 implements CHANGE-005
using existing worker/process utilities; TASK-013 native bridge stays at its
source checkpoint while cleanup is prioritized.
