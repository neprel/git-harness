---
id: TASK-056
title: Specify automatic selected-harness configuration before run
priority: 2
points: 3
worker: manager/1
reviewer: reviewer/1
change: CHANGE-017
specs: ["git-harness/FEATURE-001#R2", "git-harness/FEATURE-002#R4", "git-harness/FEATURE-006#R1", "git-harness/FEATURE-006#R6"]
depends_on: []
---

# Objective

Prepare the smallest specification change for the owner-confirmed single-step launch workflow. Retain config as a setup-only/dry-run command; make run ensure the selected harness integration is configured before launching.

## Scope

Confirmed discovery handoff, owner2026-12-17: run with explicit --harness selects that harness. Without --harness, resolve the current harness from the selected registration (configured DIR/FILE; agent.json is only the default filename). Without either an explicit harness or usable saved harness, report a clear error. Do not infer a harness from installed clients or configure every adapter. Check and apply necessary selected-harness configuration through the existing adapter configuration path, then perform existing launch/resume/history behavior. Keep config available; owner explicitly selected this option.

Outcome: a user can launch a fresh target with run --harness H, repeat run using the saved harness, or switch explicitly without a separate preparatory config command. Reuse idempotent selective configuration and existing launch-directory/target resolution; preserve unrelated settings, native trust/approval and ownership/history behavior. run --print remains read-only and must describe required setup rather than install it. Invalid configuration or required setup failure must prevent launch with a clear command error; do not silently overwrite invalid user configuration. No new service, dependency, configuration registry, CLI flag or automatic trust.

Current source: commands/run.py calls launch preparation/interactive without configuration; commands/config.py owns the reusable configuration workflow and adapter ConfigureRequest. Existing FEATURE-002 R4 already selects saved harness; automatic setup is the new behavior. Verify references against exact approved current and coordinated CHANGE-014 replacements before drafting; do not edit frozen candidate1.0.5 or approved CHANGE-014 files. Coordinate overlap with portable-history planning from closed TASK-055; avoid duplicate implementations or conflicting active replacements.

## Acceptance criteria
- [x] Complete proposed affected specification replacements and behavioral scenarios cover explicit fresh launch, saved-harness launch, explicit switch, missing selection, repeat/no-op setup, invalid settings/setup failure and read-only print.
- [x] Requirements preserve configured registration names, correct target launch directory, unrelated native configuration/trust and existing history/resume/ownership outcomes.
- [x] Independent requirement review verifies the smallest scope and resolves findings.
- [x] Owner approves the concrete reviewed specification before implementation tasks are authorized.

## Execution

Manager2026-12-17 inspected current FEATURE-001/002/003/006/008, active CHANGE-014 FEATURE-002, CLI documentation and run/config command source. Confirmed config currently defaults to all adapters, whereas automatic run setup must select only the resolved launch harness. Discovery is ready after the owner explicitly confirmed retaining config. This task authorizes specification planning only, not product implementation or release changes.

## Review request

Reviewer/1 after draft submission: verify exact proposed contracts against the confirmed handoff, selective/idempotent merge, read-only preview and existing target/profile/history/ownership rules. No source implementation under this task.

## Review

Pending draft and independent review.

## Decisions

Owner: "Keep `config`; make `run` configure automatically (recommended)". This answers the only outstanding product-scope choice; do not repeat it. Internal factoring is an engineering decision within the approved scope, not a new owner workflow. Preserve current source qualification and original evidence.


### Manager concrete draft — 2026-12-17

CHANGE-016 contains complete FEATURE001/002/006 replacements and behavioral
scenarios coordinated after014/015. The owner-confirmed selection/retain-config
scope is preserved; reuse existing adapter setup at the resolved launch cwd,
selective no-op behavior and read-only print. Independent requirement review is
requested; final concrete owner approval precedes implementation. No product code
or frozen TASK057 source changed.


### Reviewer/1 CHANGE-016 requirements — 2026-12-17

PASS exact4file requirements/scenario draft; hashes/verdict in CHANGE-016 CHANGE.md Review and probes/TASK-056-run-auto-configuration/reviewer-1/CHANGE-016/verification.json. Explicit→saved→error, selected-only sharedconfigflow/effective Native launchcwd, selective no-op/user/trust preservation, setupfailure/no launch and strict printnomutation consistentwithownerconfirmedhandoff. Exact014/015/currentcoordinatedbases andscenarioabsence verified; predecessorclosure/base/applicationconditions retained. No blockingfindings/newownerdecision or implementationclaim. Finalconcreteownerapproval stillpendingmanagersequencing. Fourdraftcontents/current/predecessor specs andfrozenTASK057440runtime unchanged; no tests/source/Native/build/network/CI. TASK056 remainsWORK.


### Manager/1 worker submission for formal task review — 2026-12-18

Owner: "i approve" in reply to exact reviewed017R1 specification/task plan. Approval: probes/TASK-064-simplification-discovery/owner-approval.json; immutable accepted payload in approved-r1-85c52ffa and requirement review in reviewer-2/change-017-r1-review.json.

Original CHANGE-016 planning/reviewer1 verdict is preserved in archive/CHANGE-016-run-auto-configuration, superseded without application under approved017. Full017 independent review by reviewer2 and direct owner approval cover the same auto-config intent, exact FEATURE-001 replacement and all seven retained scenarios; no original points or identity changes. Review the coordinated auto-config planning deliverable and archive outcome, not unrelated runtime implementation. TASK-065 depends on this task being formally accepted and closed.

Worker planning deliverable is complete; checkboxes reflect worker evidence, not self-review. Independent reviewer records the task verdict and moves to done/manager if accepted; manager closes only after that acceptance. Original approvals/findings retained.


### Reviewer/1 FORMAL ACCEPT — coordinated planning — 2026-12-18

PASS TASK-056 AC1–4 for exact owner-approved CHANGE-017 R1 packet `85c52ffabbfef69ee6296a075fbbc877a5698f00af13d787cbec9f4659b7dfde`. Independently verified canonical15-file immutable approved snapshot, same-packet reviewer2 R1 PASS and owner approval, unchanged exact FEATURE001 replacement, all seven retained auto-config acceptance cases, selected-only/idempotent/configured-name/effective-launch-directory/read-only print/error-no-launch/native-trust/history preservation scope, and TASK065 dependency on formal056 closure. Original four CHANGE016 contents and reviewer1 review match prior evidence; archive status superseded without application, no duplicate active016.

[Focused review](../../../probes/TASK-056-run-auto-configuration/reviewer-1/CHANGE-017-coordination/REVIEW.md) and [verification](../../../probes/TASK-056-run-auto-configuration/reviewer-1/CHANGE-017-coordination/verification.json) preserve scope and exact checks. No unrelated017 re-review, product/spec implementation, tests/Native/build or owner mutation. Points3/worker manager1/reviewer1 and original review/history preserved; planning acceptance only. Atomic review→done/manager; manager alone closes before dependent TASK065 eligibility.


### Manager closure — 2026-12-18

Close TASK-056 after original reviewer/1 independently ACCEPTed the coordinated auto-config planning deliverable under owner-approved CHANGE-017. Original CHANGE-016 content/review and superseded-without-application outcome remain preserved. All seven acceptance scenarios are retained. Points3 and identities unchanged. This close satisfies the TASK-056 dependency of TASK-065; TASK-065 still waits for TASK-066 closure. Full approved release59points:060,064,056 closed (9points),50implementation/verification points remain.
