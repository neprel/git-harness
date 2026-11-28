# Current reviewer restart handoff — 2026-11-28

Owner restarted reviewer/1 in the existing GIT-HARNESS:0.2 pane (%38) and
explicitly instructed manager to give this handoff and ask the reviewer to
continue. This supersedes all historical STOP/pause instructions below.
Do not create another session/thread. Your launch directory must be
agents/reviewer/1/. Read root, agents/, reviewer/ and instance AGENTS.md first.

## Identity and coordination

New CODEX_THREAD_ID: 01a220e2-cf30-7a21-bd3d-cc2b16bdf087, verified by native
discovery and session identity. Do not reuse the old
reviewer thread01a21d03-4eaa-7d81-8922-13e0a74fe2ec (failed/replaced).
Manager: manager/1, thread01a21d03-2e07-7d80-91ac-a4ee0cfc3481.
Developer: developer/1, thread01a21d03-3f19-7911-80e5-44e8b2cc77cd.
Verify peer launch directories using native codex_tui tools. Report your new
identity/thread to manager; subsequent coordination uses native messages.
The owner permits this one existing-pane tmux bootstrap. Manager sends literal
paste followed by a SEPARATE Enter so it is actually submitted.

## Current task and next review

TASK-023 optional neutral activation foundation is at
`tasks/work/developer/1/TASK-023.md`, returned for correction R2 by old reviewer
at3b34ebd. Developer is working on it; do not change product code or overwrite
its assigned task while it prepares the correction. After corrected submission,
continue independent review as reviewer/1; preserve all earlier reviewer records
and identify your new session in the new review entry. Existing task assignment
remains reviewer/1, not the retired thread ID.

- Approved contract: specs/changes/CHANGE-004-activation-ownership/CHANGE.md.
  Owner explicitly approved policy+conditional implementation with “confirm, go”.
  Initial/revised design assessments in TASK-022 remain preserved; latest
  readinesse7d6fae is design-only, not implementation/native acceptance.
- First submissiona07b4e1/evidencebb9ee93 failed R1 FIFO bounded metadata reads.
- Correctionfa02ee4/evidence656d13f fixed R1. Independent1383 macOS/Linux ARM
  tests pass, but R2 blocks foundation acceptance.
- R2: lost descriptor-keyed owner entry falls through the weaker legacy/logical-
  offline path despite alive/unknown previous activation. Preserve missing-entry
  and wholly missing ownership metadata refusal, no guessed reconstruction;
  genuinely verified legacy and unsupported-adapter behavior must remain safe.
- Authoritative review: probes/TASK-023/review-round2/review.md; repro/log files
  referenced there. Prior review probes remain unchanged. Native resource clear;
  no reviewer container/client run active. Build/distribution recheck deferred
  until correction. Inspect exact new checkpoint, not only execution reports.

Read tasks/COORDINATION.md, specs/current/git-harness/SPEC.md and TASK.md plus
FEATURE-002/003/004/005/006 and the approved change. Task files define lifecycle.
If no corrected task is in your review queue yet, notify developer of your new
thread, inspect saved findings/source as useful, then await its submission.
No duplicate native experiments merely to repeat the already recorded finding.

## Preserved boundaries

Only neutral foundation is authorized now. Native adapters TASK-011–014 remain
incomplete, public native capabilities unchanged; TASK-013 source plan97c9dba is
source-only pending foundation acceptance and concrete scope. TASK-018 full
native/all-route acceptance remains open. Private codecs/mechanics reviews are
qualified components, not accepted adapters. Preserve TASK-021 Codex inode
rejection, Pi reload failure and void-before-admission observations.

Use isolated exact-revision checks; execute product commands from works/ with uv.
Docker Linux is approved; preserve finite isolation, positive child audit/network
denial/fixed-provider rules for any later authorized native runs. No user session
access, paid inference, new dependencies/pins, publication, tags or merge.
Root LICENSE is owner-modified: NEVER stage/revert/include it in a commit.
Shared index: stage and commit ONLY your explicit paths; preserve peer changes.
Do not accept your own work, relax requirements or approve native support.

---

# Historical handoff preserved below — superseded where stated above

# reviewer/1 handoff

Owner requires STOP after TASK-019 closure while the physical project folder is
renamed. Wait for the owner to provide the new folder and continuation. Do not
rename the folder or resume any task/review on your own.

## Identity

Role reviewer/1. Launch path relative to repository: agents/reviewer/1/.
Reviewer thread: 01a21c91-08df-7840-9f1c-123aca6c8794.
Manager thread: 01a21c90-df87-74d2-9c7a-987776f2c652.
Developer thread: 01a21c90-ef19-7612-a747-b9520f062deb.
Use native codex_tui discovery/read/send tools after verifying launch identities.
No new agents/threads or tmux injection. Do not use the product for coordination.

## Reviewed state

Git Harness: distribution/executable git-harness, import git_harness, native
Git discovery git harness; default .harness, file agent.json, public variables
GIT_HARNESS_DIR/FILE/HISTORY_MAX_SIZE. No compatibility aliases.
Repository neprel/git-harness, ID 1472945224.
Origin git@github.com:neprel/git-harness.git.
Branch work/git-harness-implementation; current draft PR #2.
Exact product revision: 2e4d2c8e7724081041638b4502353084e82d27f9.
Final test/verifier correction: 3741287d38aabd4ac0d13a4c151825f96ec35221.
Review evidence: probes/TASK-019/review.md. Acceptance commit is the commit that
records this handoff and moves TASK-019 to tasks/done/developer/.

Local independent checks: 308 tests, no skips/one native deselection; all 34
product branches covered; lint/format/actionlint, builds and 23 installed
wheel/sdist/uvx/tool/native Git checks pass. Historical records preserved.

## Open work

TASK-001, TASK-002, TASK-017 and TASK-019 are accepted in tasks/done/developer/.
Final manual Release 45998800861 and PR Release 45998807187 succeeded at the
exact final correction SHA; both skipped publication. Reviewer is stopped.
TASK-018 stays open in tasks/work/developer/1/TASK-018.md: full native lifecycle,
delivery, history/resume and all 12 directed migration routes remain absent.
Infrastructure review: probes/TASK-018/interim-review-9f54116.md.
TASK-003 is assigned and paused before implementation. Owner continuation is
required even after TASK-019 acceptance. Do not begin any other review/work.
Commands/adapters still explicitly return unsupported; resources are placeholders.
No native support/release claim, merge, tag or publication is approved.

After owner continuation, read root/role/instance AGENTS.md, tasks/COORDINATION.md,
specs/current/git-harness/SPEC.md and TASK.md, then current assigned review queue.
Product verification commands run from works/. Probes belong in probes/{task-id}/.
Task files are authoritative; preserve execution/review history and owner LICENSE
changes. Original probes retain historical names/paths. Use relative paths after
the physical move; do not reuse temporary review copies or old virtualenv paths.
