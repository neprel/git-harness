# TASK-055 R1: independent snapshot continuation

Developer/1, 2026-12-17. Discovery correction only; pending independent review. This document supersedes the handoff/concurrency conditions in original FINDINGS.md minimal direction items 3–5, the relocation/other-computer/missing-session/writer scenario rows, and the owner-interview questions. Original findings and all six evidence files remain unchanged. Their ignore/schema/source observations and stated synthetic-control limits remain applicable.

An independently validated immutable Git/copy snapshot can be the input to a NEW local Native session under a future approved portable format. Machine B does not inherently need proof that machine A stopped: A continuing to change its independent storage cannot change B's fixed input. Source identity and old SID remain provenance, not authority over B's local processes. This proposal does not establish that the present legacy implementation supports that operation.

## Corrected scenarios and limits

| Situation | Current legacy constraint | Proposed behavior for later requirements review |
| --- | --- | --- |
| B receives a validated immutable Git/copy snapshot; A continues independently | Stored exact contexts and source guards may refuse absent/mismatched bindings on B. No current bypass is authorized. | Create a new verified local Native session from the fixed validated content using B's current target and default/custom profile. A's remote inactivity is not an inherent prerequisite. Preserve old events, boundaries and provenance; do not reuse A's SID as local authority. |
| Checkout is renamed/moved, or a separate local copy is made | Existing cwd/profile/target/proof checks may reject or retain the old origin. | Distinguish continuation from an independent validated snapshot into a new local session from same-SID relocation or reuse of existing local bindings. The first does not inherently need remote shutdown; the latter retains exact applicable local checks and needs separately approved behavior. |
| Local Native session is absent | Legacy known-missing context, absence proof and unresolved import states remain distinct and can refuse. | A snapshot explicitly valid for new local continuation need not acquire authority over the old remote session. Validate the receiving local destination and retain its applicable writer, ownership and transaction guards. Missing required legacy context alone does not become such a snapshot. |
| Same checkout and existing local Native binding are reused/resumed | Exact local source/cwd/profile/cursor/prefix and ownership checks apply. | Preserve those checks. A copied or stale descriptor, coincidental SID, or missing proof cannot authorize local resume. |
| A local destination has a live/conflicting/unknown writer, changed source prefix, or pending uncertain import | Existing refusal/recovery rules protect that local state. | Preserve applicable local refusals and uncertain-write protections. A portable input is not permission to overwrite that state, repeat an uncertain import, or treat a changed local prefix as valid. |
| Two hosts mutate the SAME live shared store | Local locks/proofs are not distributed coordination. | No multi-host writer guarantee is established. Do not infer remote inactivity or add a distributed service/lease/workflow from this discovery. Requirements would need separate owner scope. |
| Independently continued snapshots later diverge | Existing source/prefix validation does not authorize merging divergent histories. | No automatic branch/history merge is proposed. Independent continuation does not imply merge support. |

The snapshot must be fixed, validated input; an unverified copy of actively changing files is not proven consistent merely because it was copied. That distinction does not impose a mandatory new owner stop/handoff workflow. How the approved design obtains and validates a consistent snapshot is later engineering work. No Native materialization, relocation, or cross-computer success was tested by the original metadata controls.

## Corrected minimal direction

Retain immutable canonical conversation content and provenance. Keep machine-local Native origins and proof/transaction state within the existing local storage boundaries where required. Use the receiving target and current configured profile for a NEW local continuation. Preserve every applicable local owner/writer/source/prefix/import/uncertain-write guard. An independent snapshot's remote provenance alone does not create a remote-writer observation requirement.

Current strict legacy readability and exact context protections remain in force until approved format/contract changes provide an explicit portable-snapshot operation. Do not strip contexts, rebase old paths, silently turn missing legacy context into portable authority, rewrite Native history or repair TASK053's uncertain extended import. No shared-format, local-format or migration implementation is authorized.

Original feasibility observations about retained older references, ownerless imports and at-most-one owner slot remain relevant to local legacy resume/import preservation. They are not grounds to require B to reconstruct every remote Native binding before creating a fresh local continuation from an independently validated snapshot. Engineering must distinguish those operations in the approved design.

## Behavior decisions for the manager's owner interview

- Confirm the intended continuation behavior: independent Git/copy snapshot into a new local Native session, same-SID relocation/resume, or both. Independent snapshot continuation can coexist with A continuing separately; it does not promise branch merging or simultaneous mutation of shared live storage.
- Confirm legacy-data/migration behavior: retain valid version1 readability and content/provenance, define explicit portable continuation versus exact local legacy resume, and decide older-client refusal expectations. Existing commits retain old paths; no Git-history rewrite.
- Confirm the expected response when the receiving local destination has conflicting/unknown activity or an unresolved import. Preserve local protections; do not infer that portable provenance resolves those conditions.

Project anchor derivation, relative-hint necessity, internal JSON layout and exact placement of local records are later approved design decisions, not additional user-selected filenames or workflow requirements. Existing explicit/nested/outside-Git targets and current local profiles remain engineering constraints. No new registry, service, dependency, CLI option, distributed workflow, source/spec edit or CI watcher is proposed.

## Verification and scope

R1 is a clarification of proposed behavior and its limits. Original 63 Git checks, five schema controls and context-preservation/refusal results are reused; no repeat or Native run is needed. The adjacent verification receipt checks all original six file hashes and their manifest, frozen 440 source hashes, clean product/index state and root LICENSE. These checks establish preservation, not implementation of the proposal. Independent review remains pending.
