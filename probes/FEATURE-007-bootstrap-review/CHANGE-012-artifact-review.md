# CHANGE-012 independent artifact verification

Reviewer: reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Base: `ceb237196d422593a2846a3b5e9a043ef63eb1c1`.
Verdict: **verified for specification planning; no blocking artifact findings**.
This is not implementation acceptance, application of the change or owner approval.
The [content manifest](CHANGE-012-artifact-review.json) identifies the exact
nine replacement artifacts and CHANGE.md before the review entry was appended.

## Scope and consistency

Compared every replacement with its recorded Git base. CHANGE.md Purpose, Scope,
Design, Verification and Decisions record the confirmed existing-product
correction: all five native adapters, latest official test releases, and current
documentation without concrete harness-release support tables. Observable
acceptance examples cover unchanged contracts across changed release/build bytes,
wrong ownership/session/peer, malformed contracts, stale callbacks and uncertain
admission. No unresolved new product choice or additional feature was introduced.
The owner's recorded bootstrap exception permits this review through the previous
Codex channel before managed-fleet readiness; it does not declare that fleet ready.

| Artifact | Verification |
| --- | --- |
| SPEC | Linux/macOS actual interfaces replace historical CI CPU/build admission; unsupported/unknown/uncertain distinctions remain. |
| FEATURE-003 R6 | All-five policy covers application releases and distribution fingerprints; actual executable/entry/process/session contracts, internal formats, cursors, deterministic identifiers and managed-resource checks remain. |
| FEATURE-006 R1 | Clarifies the helper is installed Git Harness, not a pinned native client; existing configuration preservation, dry-run, idempotence and trust boundaries remain. |
| FEATURE-007 | Codex native identity no longer depends on release equality; historical evidence stays historical and configured-mode limits remain. |
| FEATURE-008 | Claude release gates are removed without removing parent/birth/UID, consent, profile, channel or lifecycle contracts. |
| FEATURE-009 | OpenCode routes and request/response shapes are validated as actual contracts rather than selected by app release. |
| FEATURE-010 | Pi app/Node/entry/module fingerprints cease being fixed build allowlists; actual package/entry, extension/session and admission/history requirements remain. |
| FEATURE-011 R7-R8 | Latest official resolution, actual manifest reporting and normal download integrity replace old client pins; isolation, existing functional gates, action/uv pins, two workflows and historical evidence remain. |
| FEATURE-012 | Antigravity release/hash/size/CI architecture vetoes are removed; actual native interfaces, settings/source binding, ownership and history limitations remain. |

Unchanged FEATURE-001/002/004/005 do not require native application-release
allowlists. FEATURE-005's reviewed upstream revision and internal versioned event
model are separate protections and remain. No existing .puml or .feature artifacts
were found under the current specification/change trees. The existing executable
contracts and concrete positive/refusal examples suffice for this correction;
no new diagram, scenario framework, dependency or public mode is required.

## Nonblocking wording recommendations

1. FEATURE-003 R6 says not to require "a native binary size/hash". In context,
   CHANGE.md Design and the rest of R6 prohibit fixed build allowlists while
   preserving actual identity and integrity. Say "a preselected native build
   size/hash allowlist" to avoid reading this as a prohibition on observed
   fingerprints or normal package integrity.
2. FEATURE-006 R1 says "verified installed Git Harness executable". State
   explicitly that its existing version/origin/resource binding remains.
   `works/src/git_harness/invocation.py` GUARD checks all three; the owner ordered
   native application-release pin removal, not removal of Git Harness's own
   installed invocation protection. CHANGE.md Design and FEATURE-003 already
   preserve that distinction, so this is a precision recommendation rather than
   a new requirement or blocker.

## Implementation review obligations and limits

The [bootstrap audit](README.md) and its source/doc indexes remain the detailed
coverage map. Its opening statement that legacy tasks remain in done describes
the pre-migration snapshot; current records are in close and the review queue is
empty. No earlier evidence or historical acceptance was rewritten for this review.

Implementation must cover hooks/extensions, direct registration/probe, launch,
send, history/context serializers and actual version provenance, not merely the
top-level adapters. Preserve old readable cursor tags and source/prefix checks;
do not fabricate old app versions as current metadata. Preserve actual executable
and package-entry binding when removing fixed hashes, including official wrappers.
Normal download integrity and Git Harness's own installed resource checks remain.

Resolve the official latest release/artifact through the existing provisioners;
verify the actual Antigravity discovery source during implementation rather than
guessing a versioned URL or falling back to an old build. This review does not
claim that resolver is implemented. Latest native writer/lifecycle invariants,
especially Codex Darwin coordinator/SID-lock behavior, require isolated native
contract evidence. The prior 119 ordinary kernel/API tests and dual-target SDK
layout checks establish neither latest-client compatibility nor native ARM
acceptance. No claim of universal release compatibility is made.

No tests were rerun for these specification-only artifacts. No product, workflow,
installed package, user configuration, session, trigger or history was changed;
no native client, paid inference, publication, new session, task transition,
Git staging or commit was performed. LICENSE remains at SHA256
`fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`.
