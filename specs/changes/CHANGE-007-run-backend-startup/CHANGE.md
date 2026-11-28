# CHANGE-007: Start a required native backend during actual run

Status: proposed; under reassessment against session-migrate reuse. Owner approval pending. No implementation authorization.
Manager: manager/1. Reviewer: reviewer/1. Related work: TASK-013.
Date: 2026-11-28.

## Problem and evidence

FEATURE-002 R4 and FEATURE-005 R5 require saved-session run with verified history.
OpenCode's official history API needs a running backend. Current Core checks
history/activity before asking the adapter for its launch plan, so a saved run
cannot reach the native startup when its backend is stopped. Official CLI export
can start a service and is not a read-only workaround.

Source findings: probes/TASK-013/backend-startup/source-findings.md.
Independent assessment: probes/TASK-013/backend-startup-review/assessment.md.
CHANGE-006 retained history origin and recovery context but explicitly did not
authorize startup. Existing live-backend and same-harness restoration proofs stand.

## Proposed interface and ordering

Add one optional START_BACKEND capability and start_backend adapter operation:

```
BackendStartRequest(launch: LaunchRequest,
                    references: tuple[NativeSession, ...], timeout: float)
BackendStartResult(started: bool)
```

Reuse existing canonical registration path, launch directory/environment, saved
SID and typed native references. Pass only references belonging to the selected
adapter. No new LaunchRequest/profile fields or persisted setup record. Adapters
without the capability keep their existing path. Advertising it without an
implementation fails explicitly. The result acknowledges setup/no-op only; it
does not attest history, inactivity, registration or CURRENT authority.

Actual interactive run fixes selection under the existing launch lease and
validates descriptor-keyed predecessor proof, local owner and outstanding launch
intent before calling this bounded operation. Retain exact descriptor/proof/history
pins across the call. Place the call before native guard/read operations requiring
the backend. After setup, reread and compare those pins and perform every existing
guard, synchronization, native prefix/activity and final locked pre-spawn check.
Preserve lock ordering; if a lock is released over setup, exact post-call comparison
is required. Concurrent changes or unknown setup do not permit TUI launch or a
fresh-session fallback. Core must not repeat an official startup invocation whose
outcome is uncertain. The native command's own bounded internal behavior is not
changed by this rule.

Read, probe, sync, configure, pure launch planning and run --print do not invoke
startup. Preview may report uncertainty when a stopped backend prevents required
verification. A service started by actual run may remain after later validation
fails; report that outcome and retain normal native service ownership. Existing
stop semantics do not change.

## OpenCode implementation boundary

Use the pinned official native service-start operation inside its package. Before
starting, determine the requested backend mode/profile and effective native
ServiceConfig env overlay using verified native rules. In particular, a profile
requesting standalone behavior must not silently receive a managed service.
For saved history, require the selected
service-file/effective database to match its known origin. Unknown/mismatched
routing refuses before startup; do not overwrite user configuration or use guessed
caller defaults to reconstruct missing origin. For a fresh profile, validate its
requested routing and verify the actual resulting service before TUI launch.

After setup, independently verify the actual service identity, mode/version and
effective origin, then ordinary SID/history/activity proofs. CLI success alone
does not verify resume. Existing live services are not stopped or replaced.

This bounded operation starts the selected requested matching profile only. All
required retained-writer checks still run, including distinct references for the
same SID. Do not auto-start unrelated retained profiles or discard unverifiable
references. Different-profile and old v1 unknown-origin cases remain explicit
unfinished support, not permanent exclusions from the existing requirements.

No daemon, registry, lifecycle framework, credential snapshot or public option is
introduced. No origin fields are reserved for future arbitrary profile startup.

## Verification and lifecycle

After owner approval, verify the optional shared contract and native profile
selection, including configuration overrides, before claiming implementation.
Use the existing isolated pinned-native foundation for a bounded actual stopped
matching backend -> actual run startup -> same saved SID/prefix (or verified
canonical restore) -> receiving TUI/new-turn proof. Verify preview/read/probe/sync
do not start services; mismatch/unknown routing refuses before startup; an existing
live service is preserved; busy/unknown retained writers block; changed pins after
setup prevent TUI launch; timeout never becomes fresh fallback.

macOS, different-harness routes and complete TASK-013 acceptance remain separate
required work. After related implementation and independent acceptance, synchronize
current specifications and archive this change with the same identifier.

## Review and approval record

Owner requested reinspection and reuse of session-migrate's ready migration,
import/export and storage mechanisms before deciding this proposal. Manager,
developer and reviewer are comparing its official standalone CLI orchestration
with the proposed shared startup operation. Earlier source verification below
is preserved; it does not establish that this operation is the simplest solution.
No owner approval has been given for CHANGE-007.

The source-level candidate has independent assessment linked above. This concrete
change requires reviewer verification and owner approval before implementation.


Reviewer/1 verified this concrete document against source assessment `f4fd60b`
and current pure launch/history/ownership ordering. No material completeness,
consistency or feasibility blocker was identified for the stated bounded selected
profile operation. Reusing LaunchRequest/NativeSession plus timeout/result ack
keeps native interpretation inside its adapter; pre-start effective profile match,
post-call pins/all ordinary proofs, non-mutating preview/read/probe/sync and
unrelated retained-writer refusal are explicit. No future profile fields or
framework are needed for this subset. Different-profile/v1 gaps remain unfinished
requirements, not waived requirements or full TASK-013 completion.

Implementation must preserve the existing local live/unknown-owner and unknown
launch-intent refusals before mutation. Native service.start uses Service.ensure,
whose recovery behavior is not itself proof of a create-only operation; verify
that the adapter does not invoke recovery/replacement for a known live or unknown
incumbent, and do not infer safe startup from CLI exit alone. Existing native
configuration's env overlay must be included before start, with actual resulting
origin rechecked afterward. These are verification obligations of the written
preservation/profile contract, not new public requirements or native acceptance.

Ready for owner decision on this bounded scope. This record is reviewer
verification only; status remains proposed, owner approval pending. No product
implementation, native experiment, spec synchronization or approval was performed
by this review. Preserve all previous component evidence and owner changes.

Reviewer/1 checked the latest retry/mode clarifications against developer source
assessment `2a6e9be` and pinned ServerConnection/ServiceConfig/Service.ensure.
They resolve wording without changing the reviewed bounded scope: Core does not
repeat an uncertain official startup invocation; native bounded internal ensure
behavior is not redefined. Requested standalone mode (including disabled managed
configuration) cannot silently receive a managed service. Existing incumbent,
profile/origin and post-call proof obligations remain. No material blocker added;
ready for owner decision, still proposed with approval pending. No implementation
or native acceptance follows from this source clarification review.
