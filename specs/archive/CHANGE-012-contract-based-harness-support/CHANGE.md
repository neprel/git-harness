---
id: CHANGE-012
title: Use actual harness contracts instead of release and CI artifact allowlists
status: implemented
base_revision: 533d86938ac2e8a2869eb1b3ab9dddb941b108f6
approved_revision: 6180aaa78cae2ad2b0135ff204ce4529492b7a07
amendment_status: approved
amendment_approved_revision: 200f9b8b10ca34cb05fca487a56d088f13472127
interactive_diagnostics_status: approved
ci_job_limit_clarification_status: owner-authorized-minor
interactive_diagnostics_approved_revision: 98ce29f4263da1772719ba4b2557a4658ccede91
interactive_diagnostics_base_revision: 4a83f3409950ae08c52ee48fcc448c32ca9d59ac
amendment_base_revision: 4e41671bb99e157e052435dd4475f8a8009fb2d2
---

# Purpose

Owner-observed bootstrap failure: installed Git Harness refuses Codex configuration
on an Apple Silicon Mac because adapter capabilities are tied to a CI CPU tuple.
Read-only audit also found fixed release, binary hash/size and distribution-module
allowlists that reject otherwise compatible harness updates.

## Scope

Owner decisions on 2026-12-08 authorize removing harness release pins and binary
hash allowlists for Codex, Claude Code, OpenCode, Pi and Antigravity; tests always
use latest published releases; README/user documentation omit concrete harness
release numbers. Use Linux/macOS interfaces rather than CI CPU selection.

No new backend, provider, public option, dependency, generic compatibility
framework, history migration or unrelated security scope. No source/config changes
or owner-host native executions are authorized by this draft review step.

## Changes

Complete replacement contracts are in `git-harness/` beside this file.

| Artifact | Operation |
|---|---|
| `specs/current/git-harness/SPEC.md` | modify |
| `specs/current/git-harness/FEATURE-003.md` | modify |
| `specs/current/git-harness/FEATURE-006.md` | modify |
| `specs/current/git-harness/FEATURE-007.md` | modify |
| `specs/current/git-harness/FEATURE-008.md` | modify |
| `specs/current/git-harness/FEATURE-009.md` | modify |
| `specs/current/git-harness/FEATURE-010.md` | modify |
| `specs/current/git-harness/FEATURE-011.md` | modify |
| `specs/current/git-harness/FEATURE-012.md` | modify |

Current affected files are tracked at the recorded base. There is no other active
change affecting them. README, works/docs, runtime adapters and existing CI test
provisioning are implementation coverage, not extra contract artifacts to apply.

## Design

- Remove runtime application-release and native build allowlists, not real OS,
  executable/entry/process/peer/session, contract or history protections.
- Retain internal schema/codec/protocol versions, source-prefix integrity and
  existing Git Harness managed-resource identity. Actual native release metadata
  is observational and must not be fabricated from an old constant.
- Resolve latest official harness releases in the existing provisioning flow;
  retain normal package integrity and record actual artifacts in reports. Keep
  unrelated uv/dependency/action pins. Do not add another workflow or updater.
- Keep public docs focused on functions/contracts; preserve historical evidence.
- Current Codex macOS helpers passed existing ordinary-process kernel tests on
  arm64 without ABI changes. Native compatibility still needs isolated latest
  contract verification; do not represent these portable results as native proof.

## Verification

Independent review must check all five adapter paths, hooks/extensions, launch,
probe/send/history/context and test provisioning for hidden release/build gates.
Changed releases/build bytes with the same actual required contract must work;
wrong process/peer/session, malformed required contracts, stale callbacks and
uncertain admission must keep their existing outcomes. Verify config dry-run and
idempotent installation without changing owner configuration. Reuse meaningful
existing tests; add targeted regressions for removed artificial restrictions.
Native checks use latest clients only in isolated Linux Docker/hosted macOS with
private configuration and local fixed mocks, without paid inference. Record actual
versions in technical reports. Preserve internal format/prefix/cursor checks and
all archived/upstream evidence. No publication without owner authorization.

## Decisions

- Implementation clarification, manager/1: replacing an old global native build
  hash with a newly mandatory per-session binary-byte fingerprint is not an
  approved requirement. Preserve executable/entry and original process/session
  invariants without that replacement byte-stability veto. Existing readable
  receipts must not become invalid merely because an unrequested observation
  field was added; do not fabricate missing owner authority or add migration.
- Owner explicitly ordered release-pin/native-hash removal for all five harnesses;
  no further approval is needed for that same scope.
- Owner explicitly requires latest releases in testing and no concrete harness
  releases in README/user documentation.
- Owner permits the previous Codex message channel until bootstrap is fixed.
- After stricter adoption/readiness rules were introduced, the owner explicitly
  clarified: "мы чиним git harness поэтому сейчас работаем без него". Existing
  manager/developer/reviewer sessions may perform this repair without Git Harness;
  normal managed-fleet startup and triggers remain outside this exception.
- Independent artifact verification is complete for the nine replacement files
  at the approved revision. The owner-authorized scope is approved for
  implementation; material deviations require owner disposition.
- New task transitions remain gated by manager adoption in rules/MIGRATION.md.

## Bootstrap adoption state

Manager inspected the 40 legacy terminal task records and their original
independent approvals. Old final manager closure is recorded at ceb23719.
Their IDs, assignments and narrative/review history are preserved in close/;
worker metadata derives only from explicit developer/executor identities. No
historical points or new review evidence were invented and no filenames renamed.
All 40 IDs are unique; preserved dependencies resolve without cycles. Eleven
maintained navigation links in six Markdown files resolve to the moved records.
Only navigation targets changed in those evidence documents; raw/upstream
evidence and archived changes remain unchanged.

The normal managed fleet is not declared ready: installed Codex configuration
still fails on darwin/arm64 and current sessions are unregistered. The explicit
owner exception above permits only the authorized repair before that readiness.
No native session, trigger, user configuration or history was started or changed.

## Independent artifact verification

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`, verified the nine
replacement artifacts against base `ceb237196d422593a2846a3b5e9a043ef63eb1c1`.
No blocking artifact findings. The confirmed all-five correction is coherent;
actual ownership, delivery, internal format and history protections remain.
Two nonblocking wording recommendations clarify fixed native build allowlists
versus observed identity/integrity, and preserve Git Harness's own installed
invocation version/origin/resource binding explicitly. This is draft artifact
verification, not implementation acceptance, application or owner approval.
Exact content hashes, scope checks and remaining implementation/native-evidence
obligations are in the [independent review](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-artifact-review.md)
and its [manifest](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-artifact-review.json).

### Final targeted verification

Reviewer/1 verified both wording recommendations resolved and the updated base
`533d86938ac2e8a2869eb1b3ab9dddb941b108f6`. The other seven replacements are
unchanged; the affected-base delta is only the maintained TASK-028 navigation
link in SPEC.md, with no contract conflict. No blocking artifact findings remain.
Ready for manager implementation assignment within the owner-approved scope;
this does not accept implementation or declare managed-fleet readiness.
See [final verification](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-final-artifact-review.md)
and [exact hashes](../../../probes/FEATURE-007-bootstrap-review/CHANGE-012-final-artifact-review.json).

## Proposed amendment: tolerant native fields

Owner confirmed the additional behavior on 2026-12-08: evolving native fields
receive best-effort handling. Unknown extra fields and missing nonessential fields
produce a visible warning while available behavior continues. The owner then
replaced the initial impossible-operation suggestion: missing essential data
ends only the requested command with a clear error, not a warning-only skip.

Confirmed discovery scope: all five existing adapters and their current native
payload/history consumers; no new provider, transport, dependency, configuration
option, compatibility framework or logging service. Success examples: an added
unused native metadata key does not block message/history behavior; missing native
release metadata warns without blocking; missing recipient SID with no verified
source errors only the message command and makes no delivery claim. Required
conversation content and existing internal cursor/prefix/admission protections
remain. The owner-confirmed boundary is ready for specification planning.

Complete proposed replacements FEATURE-003 R6 and FEATURE-011 R7 above contain
this amendment. Other seven replacement artifacts are unchanged. Original
approval and review history at6180aaa7 remain valid for their exact original
scope; this draft amendment is not yet independently verified or approved for
implementation. Current specs are not applied or rewritten. Verify these two
replacement deltas, reconcile material conflicts, then obtain owner approval of
the concrete amendment before assigning implementation. Existing TASK-044
Antigravity observation continues under its already approved scope.

### Amendment independent verification

Reviewer/1 verified exact draft200f9b8b10ca34cb05fca487a56d088f13472127 with no material findings. Only the two stated replacement deltas changed; the other seven remain byte-identical. Ready for final owner amendment approval; no new implementation authority or current-spec application is claimed. See [assessment](../../../probes/TASK-044-contract-docs-integration/reviewer-native-field-amendment/ASSESSMENT.md) and [hashes](../../../probes/TASK-044-contract-docs-integration/reviewer-native-field-amendment/review.json).

## Original-scope implementation outcome

Tasks041/042/043/044 are independently accepted and manager-closed for original approved6180aaa7 scope. Exact product70b6c1df/tested63f000c1 passed hosted CI48086070902 at e97752b2: all13jobs, all five adapters and one shared cycle per required OS. [Formal acceptance](../../../probes/TASK-044-contract-docs-integration/reviewer-final-task/ASSESSMENT.md) and [hosted evidence](../../../probes/TASK-044-contract-docs-integration/hosted-review-48086070902/ASSESSMENT.md) preserve actual counts, provenance and limits. No package publication or fleet bootstrap occurred.

The native-field amendment at200f9b8b remains draft awaiting final owner approval and a subsequent implementation assignment. Do not treat original task closure or green CI as implementation/approval of that amendment. Final current-spec application/archive must not apply its unapproved replacement delta; this change remains open pending that owner decision.

## Owner amendment approval, 2026-12-09

Owner replied «подтверждаю» to the independently verified native-field amendment
at200f9b8b10ca34cb05fca487a56d088f13472127. Its exact FEATURE-003 R6 and
FEATURE-011 R7 replacement bytes remain unchanged from that review. This
supersedes earlier pending-approval statements without rewriting their history.
Unknown additional/missing nonessential native fields warn and continue; missing
indispensable data ends only the invoked command with a clear error, not a
warning-only skip. TASK-045 implements and independently verifies this approved
amendment. Original TASK-041..044 approvals/closure and hosted CI remain their
original exact-scope evidence, not acceptance of the new implementation.
No new dependency/framework/transport or package publication is authorized.

## Proposed amendment: interactive diagnostic file, 2026-12-09

Owner confirmed the discovery scope: Git Harness warnings during the open native
TUI go to an accessible diagnostic file; ordinary CLI commands retain stderr.
Goal: preserve diagnostics without painting over native input. The local original
cycle twice recorded a Codex warning at the Claude empty-input guard. The corrected
DSR responder did not resolve this separate boundary. Actual last-run PTY bytes
contain no cursor query and include a warning after the Claude header; the exact
emitter and historical/hosted cause remain unproved. The source has a legitimate
separately executed Claude supervisor warning path that outer-only capture cannot
cover. See [boundary assessment](../../../probes/TASK-045-tolerant-native-fields/reviewer-core-stderr-boundary/EXEC-HELPER-QUALIFICATION.md)
and [read-only design](../../../probes/TASK-045-tolerant-native-fields/DIAGNOSTIC-FILE-DESIGN.md).

Confirmed discovery authorizes planning, not this draft's implementation. Complete
replacement deltas are limited to FEATURE-003 R6 and FEATURE-011 R7; the other seven
artifacts and earlier approval revisions remain unchanged. Current contracts and
archived changes are untouched. No new artifact/change ID, dependency, transport,
public option, environment variable, logger service or lifecycle process is added.

The proposed file is the resolved target's existing runtime directory plus
`diagnostics.log`, append-only with existing private-file permissions. Document
its deterministic path; no extra command or runtime announcement is required.
Core and the owned Claude helper establish their own Python stderr contexts,
without changing guarded helper argv or native fd2. Other CLI commands retain
stderr; native output and canonical history stay unchanged.

The concrete failure policy is part of this proposal for owner approval: opening
fails the command with status1 before starting Native; after a successful open,
any write/flush failure (including preparation before spawn and final flush)
follows one deferred policy. It does not prevent the existing launch sequence;
it is reported at command completion after any started native lifetime/cleanup,
preserving any nonzero status or using1, without throwing from warnings into
decoding/admission, fallback TUI
output, forced native termination, retries or memory-log infrastructure. This is
a command diagnostic failure, not a native client failure or timeout.

Verification uses ordinary file/PTY controls and existing native selections/cycle,
with captured diagnostics retained/reviewed and all original functional assertions.
TASK-045 remains work; its partial outer-only fixture patch is not this product
implementation and cannot establish complete coverage. Independently verify these
exact deltas, obtain final owner approval, then update its implementation scope.
Earlier source/R1/R2/DSR approvals retain their original scopes.

### Interactive diagnostics independent review correction

Reviewer SPEC-R1 found that the initial wording covered mid-run I/O failures but
left preparation-before-spawn and final flush ambiguous. The revised proposal
uses one deferred policy for every write/flush failure after a successful open;
it preserves the existing launch sequence and reports diagnostic loss at command
completion, after any started native lifetime and original cleanup. Opening
failure still prevents spawn. This is proposed concrete behavior, not a new
implementation authorization. Prior review findings and approval history remain.

## Owner interactive-diagnostics approval, 2026-12-09

Owner replied «подтверждаю» to the independently verified concrete specification
at98ce29f4263da1772719ba4b2557a4658ccede91. Reviewer SPEC-R1 is closed; no blocking
specification findings remain. This approval supersedes earlier draft/pending
statements without rewriting their history. Exact FEATURE-003 R6 / FEATURE-011 R7
replacement bytes remain unchanged from the verified revision.

TASK-045 is authorized to implement the resolved-target diagnostics.log for
interactive Core and the owned Claude helper, ordinary CLI stderr preservation,
native descriptor/guard preservation, append/access behavior and the specified
open-failure/deferred-write-failure outcomes. Preserve all original native
functional/history/ownership assertions. No additional approval is required for
this same scope. No dependency, option, new logging service or publication is
authorized. Exact implementation still requires independent review and existing
hosted gates before task closure or current-spec application/archive.

## Owner CI job-limit clarification, 2026-12-09

The owner's explicit instruction to remove artificial timing constraints because
GitHub runner capacity varies also applies to custom workflow job caps. Repeat
48356036219 Mac Python3.13 completed5420 tests without failure, then was cancelled
during build/install by the workflow's15minute cap; GitHub's annotation explicitly
identifies that cap. The current CI also has custom5/15/110minute caps.

Apply the existing direction as a minor clarification to FEATURE-011 R8: use the
standard GitHub Actions job execution limit, without shorter custom CI job caps.
GitHub's [workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#jobsjob_idtimeout-minutes)
states the default is360minutes; we add no replacement project-specific deadline.
This does not alter product command budgets, timeout-behavior tests, functional
assertions, permissions, matrices, native isolation or publication authorization.
Only the existing CI workflow and assertions/docs requiring its custom caps need
correction; Release publication steps are outside this task's change. No new
workflow, dependency, artifact or owner-confirmation round is required for the
same explicit direction. Independent review must check this narrowly scoped
clarification and resulting configuration; prior approvals/history remain intact.

## Terminal application — manager/1, 2026-12-10

TASK-041 through TASK-045 are independently accepted and manager-closed. Apply exactly the nine listed replacement files: seven original approved6180aaa7 files, FEATURE-003 approved98ce29f4, and FEATURE-011 owner-authorized minor clarification a4dadda4. All current affected files matched recorded base533d8693 before application; no conflict or unlisted TASK.md overwrite. Preserve every earlier proposal, approval, finding and superseded intermediate status above as history.

Final TASK-045 source dd664337deb5e2c4b989b70a84382e50edd8a72d, tested head11c54ddcad7d333a8e7fdf5306a779f81c0c1388, manifest13e23829782c63f486f85615be20aeabb19ceb5688866f2119cb60af1c1d6fe3. Reviewer formal acceptance: [assessment](../../../probes/TASK-045-tolerant-native-fields/reviewer-final/ASSESSMENT.md). Three complete same-head CI48486085585 attempts each passed13/13; [series](../../../probes/TASK-045-tolerant-native-fields/hosted-review-48486085585-attempt3/three-run-series.json). Existing norms directory has no normative files to reconcile. No new norm or workflow is introduced.

Applied and archived with unchanged identifier and complete approval/review history. Package publication, release tagging and installed-fleet replacement remain separate and unauthorized by this closure.
