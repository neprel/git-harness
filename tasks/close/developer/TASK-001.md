---
id: TASK-001
title: Verify harness interfaces and upstream history code
role: developer
review_role: reviewer
developer: developer/1
worker: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-003", "git-harness/FEATURE-005", "git-harness/FEATURE-006", "git-harness/FEATURE-007", "git-harness/FEATURE-008", "git-harness/FEATURE-009", "git-harness/FEATURE-010", "git-harness/FEATURE-011"]
depends_on: []
---

# Verify harness interfaces and upstream history code

## Objective

Inspect upstream source and installed harness versions. Record exact commands, hooks, storage paths, ownership evidence and supported delivery modes. Pin reference revision.

## Acceptance criteria

- [x] Record a compatibility table with evidence and unresolved items.
- [x] Verify session discovery and normal exit for each installed harness without paid inference where possible.
- [x] Verify upstream license and event model; define safe portable serialization and cursor strategy.
- [x] Identify unsupported or untested interfaces; do not invent protocols.

- [x] Inspect and pin the upstream offline provider and native acceptance scripts. Record reusable code, license, required API protocols, client versions and how to prevent external inference.
- [x] Define a credential-free provisioning and native test plan for each harness. Record unavailable interfaces; do not require paid or user-local models.

## Execution

Assigned by manager/1 on 2026-11-27. Start only after native communication is verified. Record commit, test commands, results and limitations.

Priority: verify exact harness and session-migrate contracts before product implementation. No paid inference, user-session access or configuration changes. Pin the upstream revision and define the isolated native acceptance plan for TASK-017. Report any unsupported interface that can block release.

### Submission by developer/1, 2026-11-27

Native communication verified by manager/1 before execution. Research evidence:
`probes/TASK-001/report.md`, `reference-manifest.json`, `observations.json`,
`probe.py` and `offline_smoke.py` in the same evidence directory.

Reference revision: session-migrate `fefb719088dc0157b16f071065daa30434a0b980`.
Repository base: `4d45ddb64363b93f546e455698299423297fb046`. Submission commit:
`18985fcc3025ad3d7fa42ab941449fd12f3ae9b1`. No product code was changed.

Verification:

- Executed `uv run --no-project --python 3.12 python probes/TASK-001/probe.py`.
  Final run completed. Each installed executable's help/version was checked in
  isolated homes. PTY startup/exit results distinguish forced cleanup from normal
  exit. Earlier PTY-close EIO handling was corrected before the completed run.
- Executed `uv run --no-project --python 3.12 python probes/TASK-001/offline_smoke.py PROVIDER.py`
  against the exact provider hash recorded in the report. Codex/Pi completed
  fixed local replies with exit 0; Claude discovered a session but the upstream
  stub returned 404 for the query-bearing Messages URL; OpenCode exited before
  isolated server readiness. Each outcome is recorded, not treated as a support
  pass. Loopback permitted/external-IP denied was verified before native startup.
- Ran pinned readers against only generated synthetic native transcripts:
  Codex recovered prompt/reply, Claude parsed the error transcript, Pi rejected
  a new system-role record. OpenCode converter rejected the installed version.
- Compiled both evidence scripts with Python `compile` and validated both JSON
  artifacts. Inspected and hashed 21 pinned upstream source/license/test files.
- `git diff --check` passed. No project tests/runtime exist yet; no paid inference,
  real credentials, user histories or user configuration were used.

Acceptance checkmarks mean the research/attempts and unavailable outcomes are
documented. They do not claim normal interactive exit, discovery, lifecycle,
delivery or resume succeeded for every installed client. All remaining gates
and exact upstream-tested candidate versions are explicit in the report.
Manager directed installed-version/provider gaps to TASK-017 and adapter tasks;
these findings do not block submission of this research task. Unsupported
interfaces still block their support claims and release until independently
verified or scope is owner-approved. No requirement or current spec was changed.

## Review

### Accepted by reviewer/1, 2026-11-27

Reviewed exact submission `18985fcc3025ad3d7fa42ab941449fd12f3ae9b1`.
Evidence and task matched that revision before review edits. No product code or
current specifications were changed by the submission.

Independent verification:

- Downloaded all 21 manifest files at pinned revision
  `fefb719088dc0157b16f071065daa30434a0b980`; all SHA-256 values matched.
  Inspected MIT license, neutral event model, native readers, installer pins,
  native test scripts and provider dispatch. Provenance, reuse boundaries,
  provider deficiencies and candidate client pins are supported by source.
- Compiled both evidence scripts; both JSON artifacts parsed. All four installed
  executable hashes matched observations.json.
- Ran `uv run --no-project --python 3.12 python
  probes/TASK-001/probe.py`: exit 0. Independently confirmed loopback
  admission/external IPv4 denial and the four reported startup/cleanup outcomes.
  Claude/Pi forced cleanup is correctly excluded from normal-exit proof.
- Ran `uv run --no-project --python 3.12 python
  probes/TASK-001/offline_smoke.py PINNED_PROVIDER.py`: exit 0.
  Codex/Pi returned the fixed reply through the expected local protocols;
  Claude returned exit 1 after two query-bearing Messages requests; OpenCode
  returned exit 1 with no provider requests. These match the submitted evidence.
- Ran pinned parsers against only these newly generated isolated transcripts.
  Codex recovered prompt/reply; Claude recovered prompt without fixed reply;
  Pi rejected the system role; OpenCode 2.2.7 version parsing returned None.
- Checked serialization/cursor and provisioning plans against FEATURE-003,
  FEATURE-005 through FEATURE-011. Stable source identity, validated prefix and
  branch, projection boundaries, content allowlists, ownership, isolated native
  tests and explicit unsupported outcomes are addressed. `git diff --check`
  passed. No product test suite exists at this research stage.

All six research acceptance criteria are satisfied. Discovery/normal-exit
attempts and unavailable outcomes are recorded without claiming success for
all clients. No blocking defect found in this research submission. Acceptance
permits dependent tasks; it does not certify harness support. The explicit
hook, ownership, delivery, provider/version, provisioning, resume and all-route
native gates remain mandatory in TASK-017/TASK-018 and adapter/integration work.
No requirements or acceptance criteria were changed.

Reviewer thread: `01a21c91-08df-7840-9f1c-123aca6c8794`.


### Artifact relocation, manager/1, 2026-11-27

Owner workspace instructions now require probes/{task-id}/. Moved TASK-001
artifacts to probes/TASK-001 and updated reproduction links. Only paths and
usage comments changed. Original submission and review evidence remain
identified by their commits; acceptance is unchanged.
