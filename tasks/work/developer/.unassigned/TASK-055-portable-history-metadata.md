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
- [ ] Ignore pattern purposes and actual matched/unmatched persistent files are verified accurately, including configurable names/explicit targets; any actual defect is distinguished from expected temporary absence.
- [ ] Machine-specific history metadata and all-five native lookup/materialization dependencies are identified without retaining owner conversation or secrets.
- [ ] A minimal portable-metadata proposal covers current checkout, relocated checkout, another computer, default/custom profile, absent local native session and conflicting/unknown local writer cases with clear limits.
- [ ] Existing-format readability/data preservation and current local/portable state boundaries are assessed; material decisions and exact contract/source impact are returned to manager before implementation.
- [ ] Independent reviewer verifies findings and scope; no product/spec/owner-state changes are performed as discovery.

## Execution

Queued by manager2026-12-17. Existing53/54 source qualification continues unchanged. Owner request is additive and does not authorize folding unreviewed format changes into candidate1.0.5.

## Review request

## Review

## Decisions

Do not launch Native clients, invoke even version/help, mutate owner Git ignore/history/configuration, rewrite old evidence or publish. Use existing approved ordinary tooling only when a concrete synthetic control is necessary. Preserve role authority and all previous archives/releases. No new artifact/process for routine explanations beyond this task's findings/evidence.
