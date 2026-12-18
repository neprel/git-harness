---
id: TASK-055
title: Review generated ignore rules and discover portable history metadata requirements
priority: 2
points: 3
worker: developer/1
reviewer: reviewer/1
change:
specs: ["git-harness/FEATURE-005#R2", "git-harness/FEATURE-005#R4", "git-harness/FEATURE-005#R7", "git-harness/FEATURE-006#R1"]
depends_on: []
---

# Objective

Investigate owner2026-12-17 request: explain generated Git ignore patterns and remove personal absolute paths from shared history metadata while preserving operation across developer computers. This is discovery/source-impact work, not authorization to change the history format or product behavior.

## Scope

Read-only source/approved contract analysis, using synthetic examples and existing metadata-only owner observations. Manager verified .git-harness-config-* is a mkstemp atomic config staging prefix normally removed/renamed; .agent.json.* matches hidden runtime/temp namespaces, not the public agent.json. git check-ignore confirms runtime locks/owners and history private runtime are ignored, persistent descriptor/index/JSONL remain visible. Do not change valid rules merely because temporary files do not currently exist; honor environment-configured directory/file names and explicit file targets.

Actual owner index has absolute home and launch_directory in two opaque adapter history_context values,16 canonical events. Do not copy conversation, account files, credentials or private runtime records into probes. Inspect all-five stored origin/profile/session-path/cursor relationships and existing relative-path/boot/ownership/import guards. Explain relocation of a checkout versus use on a different computer/native profile; distinguish portable conversation snapshot from local resume/materialization bindings. Propose the smallest scheme using project-relative metadata/current configured profile where valid and keeping unavoidable machine-local bindings out of shared history, reusing existing local runtime/storage boundaries. Do not promise portability by blindly rebasing native paths or guessing prior session identity/activity. Preserve context/event content and provenance; no unrequested transcript text redaction, native history rewrite, Git history rewrite, service, registry, dependency or new CLI option.

Manager is the single owner interviewer. Return actual constraints, affected contracts/source, concrete success/failure examples and unresolved owner decisions for spec-explore/spec-plan. Coordinate any proposed contract changes overlapping approved active CHANGE014; do not edit current specs or replacement files under discovery. No new format/migration/recovery implementation without confirmed scope, independent requirement review and owner approval.

Sequence this read-only work after TASK053/054 exact source commit and hosted qualification launch; do not delay or edit the current frozen candidate while investigation runs. No product dependency edge invented: eligible research can proceed while required CI is observed by reviewer.

## Acceptance criteria
- [x] Ignore pattern purposes and actual matched/unmatched persistent files are verified accurately, including configurable names/explicit targets; any actual defect is distinguished from expected temporary absence.
- [x] Machine-specific history metadata and all-five native lookup/materialization dependencies are identified without retaining owner conversation or secrets.
- [x] A minimal portable-metadata proposal covers current checkout, relocated checkout, another computer, default/custom profile, absent local native session and conflicting/unknown local writer cases with clear limits.
- [x] Existing-format readability/data preservation and current local/portable state boundaries are assessed; material decisions and exact contract/source impact are returned to manager before implementation.
- [x] Independent reviewer verifies findings and scope; no product/spec/owner-state changes are performed as discovery.

## Execution

Queued by manager2026-12-17. Existing53/54 source qualification continues unchanged. Owner request is additive and does not authorize folding unreviewed format changes into candidate1.0.5.


Developer/1 discovery READY2026-12-17 at frozen canonical440a8b1803affcdbd28b784d27bd9d213304bc6fb9a0a8dbefdbf152acfe57ee31a/HEADbb25f110. [Findings, minimal direction, scenario matrix/limits and owner decisions](../../../probes/TASK-055-portable-history-metadata/FINDINGS.md), [synthetic facts](../../../probes/TASK-055-portable-history-metadata/controls.json), [source/artifact preservation](../../../probes/TASK-055-portable-history-metadata/source-preservation.json), [packet](../../../probes/TASK-055-portable-history-metadata/evidence-hashes.json). Seven configurable/explicit/collision layouts,63 actual git check-ignore checks PASS; persistent descriptor/index/JSONL remain visible. Five current context schemas readable, all5 relative substitutions rejected; Codex/Claude/Pi cwd mismatch refuses while OpenCode/Agy retain old origin. Exact old-cursor context preservation/refusal controls PASS. No Native history/materialization success claimed.

Read-only analysis identifies13 absolute context field positions across5adapters plus local instance/proof dependencies. Minimal proposal separates portable canonical content from LOCAL part of existing checkpoint/proof/import storage, keeping opaque Native semantics and current selected destination profile; new local session continuation, not blind same-SID rebase. Existing at-most-one-per-harness owner slots cannot replace all older checkpoint/import bindings: format/transaction extension and sequential handoff/concurrency/anchor/legacy owner decisions require spec-explore and approved requirements. No new registry/service/options/dependency or implemented format/migration. R2/R4/R7 current and approvedCHANGE014 contracts conflict with arbitrary context stripping; owner interview remains with manager.

All440 Git/disk, root LICENSE, candidate1.0.5 and74 historical artifacts preserved; no product/spec/owner transcript/auth/ignore/history changes or extra CI watch. Source runner initially corrected a Path concatenation and missing required validated_from cursor; no product failure. Work complete for discovery scope; submit for independent review, not permission to implement.

### Developer/1 R1 correction — 2026-12-17

Discovery clarification complete, pending independent review. [Superseding R1 clarification](../../../probes/TASK-055-portable-history-metadata/correction-R1/CLARIFICATION.md) replaces original proposed handoff/concurrency conditions and owner questions while retaining all original findings/controls/manifest bytes. It explicitly distinguishes independent validated immutable Git/copy snapshots into NEW local sessions (no inherent remote-writer shutdown requirement) from shared live multi-host mutation, exact local legacy resume, conflicting local destination state and uncertain imports. Current legacy restrictions and all applicable local owner/writer/source/prefix/transaction protections remain unchanged. No automatic merge or distributed workflow is proposed. Owner decisions concern continuation/migration/conflict behavior; anchor and JSON layout remain later engineering decisions.

[Verification](../../../probes/TASK-055-portable-history-metadata/correction-R1/verification.json) and [exact correction packet](../../../probes/TASK-055-portable-history-metadata/correction-R1/evidence-hashes.json): original six hashes/manifest preserved; all440 source hashes match frozen a8b/HEADbb25; product/workflows and index unchanged; root LICENSE preserved. Original synthetic evidence and reviewer repeat reused; no new test/Native/source/spec/owner/CI actions. Return to global review inbox for R1 verification; no self-review or implementation authorization.

## Review request

Reviewer/1: verify actual ignore/configurable/explicit-target facts, all-five field/lookup distinctions, pure-control limits, local versus portable authority, version1 preservation and material owner decisions. Ensure no runtime/source/owner/format edit and no scope/Native inference. Reuse Source055 packet and frozen1.0.5 evidence; exercise only necessary synthetic controls. Manager interviews owner and sequences any future spec-explore/spec-plan; no implementation approval or task closure implied.

## Review

### Independent discovery review — reviewer/1,2026-12-17

RETURN for R1 scope clarification, no product/ignore defect inferred. Original six hashes and bb25/a8 source verified; reviewer repeat unchanged synthetic runner confirms7layouts/63Git checks,5valid schemas/5relative refusals,13absolute field positions and known-context preservation/conflict. Findings factual core accepted, but proposed Other-computer/relocation/sequential-handoff conditions omit independent immutable Git/copy snapshots and risk requiring unsupported remote-writer shutdown/proof. Distinguish such snapshot continuation into new local session from live shared multi-host mutation, exact local legacy/resume and uncertain-import guards; preserve all current local protections. No distributed workflow/format implementation authorized. Owner resolves intended behavior; internal anchor/JSON layout is later design. [Detailed R1](../../../probes/TASK-055-portable-history-metadata/reviewer-1/REVIEW.md), [verification](../../../probes/TASK-055-portable-history-metadata/reviewer-1/verification.json). Preserve original packet and resubmit corrected discovery. No Native/owner reads/product edits; sole CI watch27623 unchanged.

### Final discovery recheck — reviewer/1,2026-12-17

ACCEPT discovery; R1 CLOSED against superseding correction-R1/CLARIFICATION.md SHA25670fc06e5eb9ee885411bc1fae49ec48924c40b8f53ce704e22d4729ddfea51a6. Independent immutable Git/copy→new local continuation is distinct from live shared store/local legacy resume/conflicting writer/uncertain import; no remote-query/shutdown proof/distributed workflow imposed. Exact owner example in Decisions confirms normal harness exit/checkpoint A→commit/push→pull B→start second harness; it does not change git-harness stop or require extra handoff commands. Anchors/JSON layout later engineering, not user-selected workflow. Original6/correction2/prior review evidence/440a8/LICENSE/index preserved; prior independent63Git/5schema/13field/context-guard controls reused, no rerun. All5criteria met; prescribed review→done/developer transition, manager alone closes. [Final acceptance](../../../probes/TASK-055-portable-history-metadata/reviewer-1/FINAL-ACCEPTANCE.md), [verification](../../../probes/TASK-055-portable-history-metadata/reviewer-1/final-verification.json). No format/schema/migration implementation approval, Native/owner access/product/spec/history/ignore edits or new watcher; soleCI27623 continues.

## Decisions

Do not launch Native clients, invoke even version/help, mutate owner Git ignore/history/configuration, rewrite old evidence or publish. Use existing approved ordinary tooling only when a concrete synthetic control is necessary. Preserve role authority and all previous archives/releases. No new artifact/process for routine explanations beyond this task's findings/evidence.

Developer/1 claim2026-12-17 after source commit448bd61c and manager-hosted CI50010360696 launch atbb25f110. Read-only discovery only; candidate source canonicala8b/package1.0.5 frozen, reviewer is sole CI watcher. No source/spec/owner history/ignore mutation or Native operations authorized.


### Manager independent discovery review request

Route TASK055 to reviewer/1: verify findings/controls/hash packet and complete discovery scope only. Check63 actual ignore outcomes/seven configurations, five context schema/relative-refusal and preserved-context controls,13 absolute path positions and all-five Native binding constraints, without actual owner data or Native invocation. Evaluate minimal portable/local checkpoint split as a proposal, not an approved schema. Distinguish independent immutable Git/copy snapshots from live shared multi-host storage; do not introduce a mandatory remote-writer shutdown or distributed service for independent checkout snapshots without owner requirement. Native provenance is not local resume authority. Keep legacy readability and exact local writer/prefix protections as material design constraints; engineering choices such as anchor derivation/local JSON layout are for the approved design, not extra user workflow. Reuse source/control evidence and run only necessary synthetic checks. No source/spec/history/ignore/owner edit or Native. Record exact verdict/findings, accept discovery via prescribed done/developer transition if complete, preserving unresolved scope decisions for manager interview. Acceptance does not authorize portability implementation. Current1.0.5 CI stays unchanged.


### Owner exact Git handoff workflow and manager R1 recheck

Owner clarified2026-12-17: "just commit and push to git, the moving to another comp, git pull, continue"; then "history is just for moving between computers and harnesses. stop on first comp first harness, commit push, go to second comp, pull, start second harness and continue seamlessly". This confirms normal stop/checkpoint on A followed by a committed/pulled history snapshot and continuation on B using B's selected local harness/profile. No live synchronization, automatic history merge, remote process query or extra stop/handoff command is requested. The normal user stop is part of the example workflow, not a requirement for B to contact A and prove remote inactivity. These answers define desired behavior; do not commit owner .harness files in response to the wording.

Review the superseding correction-R1/CLARIFICATION.md and preservation packet against this confirmed behavior. Distinguish independent immutable history input/new local Native session from same-checkout legacy resume, conflicting/unknown local writers or pending local import; retain those applicable local safeguards. Do not ask the owner to choose internal anchors/JSON layout; preserve existing target/default/custom profile/outside-Git constraints as design inputs. Valid old-format readability and conversation/provenance preservation remain requirements; no Git or Native transcript rewrite. Accept completed discovery to done/developer when R1 is resolved; no implementation or format approval follows from discovery closure. Existing1.0.5/a8 CI remains unchanged.


### Manager closure — 2026-12-17

CLOSED discovery after reviewer/1 independent acceptance and R1 closure. All five discovery criteria are complete; original points3, assignments, findings, rejection/correction and acceptance records are preserved. The owner-confirmed workflow is normal harness exit on A → commit/push → pull on B → start the selected harness and continue the saved context. History serves continuation across computers and harnesses; the receiving machine uses its selected local profile/model. No separate export/import command, live synchronization, remote inactivity proof or automatic merge is required.

This closes investigation only. Prepare the smallest coordinated specification change for shared portable conversation history and machine-local native bindings, preserving content/provenance and valid existing-format reading. Coordinate overlapping requirements with active CHANGE-014; do not modify its approved replacement files or frozen candidate1.0.5. No format implementation, owner history edit, extra service or publishing is authorized by this closure.


### Owner portable-history approval — 2026-12-17

Owner: "portable history spec approved". Apply this approval to the confirmed portable-history behavior and independently reviewed TASK-055/R1 handoff: normal exit A, commit/push, pull B, start chosen harness B and continue context with B's local profile/model. No complete replacement specification for this change existed at the time of this approval. Manager will codify the approved behavior and route independent requirement/design verification; do not falsely label the existing discovery packet as an already reviewed implementation specification. Do not repeat a generic approval request for the already approved scope. Escalate only material newly required behavior or unresolved conflicts. Preserve active CHANGE-014 and coordinate overlapping replacement files.
