---
type: Lesson
title: Forward actual Native discovery inputs through parent checkpoints
description: Validate request fields and real module entrypoints at the owning consumer boundary.
generated:
  by: developer/1
  at: "2026-12-26T02:25:17.802622+00:00"
x-workspace-sources:
  - {task: TASK-106, revision: 16510852ce1bc66cad2c0366ad5dcb60b0ff80a6, path: works/src/git_harness/launch.py}
  - {task: TASK-106, revision: 2c7261d29d12e3e1c3900dabb9f0752adec10667, path: works/tests/unit/test_launch_periodic.py}
  - {task: TASK-106, revision: 2c7261d29d12e3e1c3900dabb9f0752adec10667, path: works/tests/unit/test_antigravity_native_discovery.py}
  - {task: TASK-106, revision: 557530ce22789e3902007ec07908e7234f899d78, path: works/tests/unit/test_antigravity_registration.py}
  - {task: TASK-108, revision: ecd2ddbe811545f420324118d393933324af725b, path: works/tests/unit/test_claude_fixture_pane.py}
  - {task: TASK-109, revision: 7d44c51641e80aedb0d0a1de32ced5cbe8d53f0d, path: works/tests/unit/test_claude_inbox_history.py}
---

TASK106's first parent checkpoint passed generic synthetic history checks but omitted SID/endpoints from its second discovery request. Claude's owning dispatch therefore returned pending before Inbox discovery; Antigravity rejected the absent SID before listener validation. Neither path reached a history read. The correction forwards the freshly observed NativeSession SID/endpoints/context together with the captured launch process and exact target, then retains ancestry and same-recipient checks. This uses actual observation, not saved addressing as authority.

Keep controlled checks at the real owning dispatch branch with Native-boundary fakes, in addition to generic process/storage controls. The corrected source controls prove a read is reached and a changed Native identity produces zero publication. They do not qualify actual Native field presence, persistence or bothOS behavior; those remain the assigned integration gates. No extra discovery registry or receipt is needed.

The same task's removal of an obsolete callback function also accidentally removed its module execution footer. Direct main() tests passed while the installed python -m callback did nothing. Restoring the footer was verified by actual isolated module execution: the old Stop acknowledges without state, while a synthetic Native status observation publishes through Core and delegates unchanged stdin. Keep invocation-level checks for supported callbacks; neither generic adapter tests nor direct function calls cover that consumer seam. This is controlled Python evidence, not an actual Native-policy qualification.

TASK108 exposed the output side of the same producer/consumer contract. Actual Claude2.1.358 preparation exited normally, but the managed fixture then failed before provider traffic because it expected tmux fields in the current Inbox action session. The owning action producer returns its Native socket, not terminal observation fields. Older fixture fakes still included tmux fields and hid that mismatch. The source correction observes the exact captured Native process environment with existing `TmuxTransport.discover_current`, verifies its private pane/foreground association and rechecks process identity. Any RAM endpoint merge stays inside that fixture observation; the original action/read recipient and descriptor remain unchanged. Caller controls now use socket-only action sessions, while foreign pane/socket and replaced process negatives test the actual seam. This is source/control evidence at ecd2ddbe, not a Native receiving/history qualification; TASK108 retains that obligation.

TASK109 demonstrates why selected Native bytes must survive failure cleanup. TASK108's strict post0 check retained a complete Inbox USER/assistant graph while canonical history contained only ASSISTANT. The Native peer USER was marked isMeta and the older Channel-only reader omitted it. Provider arrival and rendered reply had not identified that mapping cause. Extending recognition also changes historical loss semantics: an old cursor hash can include a USER previously counted as metadata. The owning reader must compare old/new consumed-prefix graph, events/provenance and omissions before appending a first unread supported suffix; already consumed omissions cannot be silently inserted or removed from losses. The bounded new format relation preserves the original imported cursor/projection on reload. Source7d44c516 and private retained-source replay establish codec/Core behavior, not new actual Native qualification; TASK108 retains that gate.
