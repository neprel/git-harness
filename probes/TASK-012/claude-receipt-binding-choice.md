# Claude receipt binding choice: original cleanup authority, not an epoch

## CURRENT clarification624ec63

Reviewer/manager clarified that the approved legacy contract does NOT require
universal proof of no missed End/ABA before any safe_terminal observation. My
earlier admission-gap interpretation below was stronger than that contract.
Optional CHANGE-004 is not universal. Current candidate is one owned foreground
Claude child, existing LaunchPlan/Core provenance, actual requested SID metadata,
and an in-memory original receipt finalized only at owned child exit. An unpaired
native End has no cleanup authority. A cross-hook receipt file/retired marker is
not needed for that limited candidate and is not authorized or implemented.
Preserve actual current SID/owner/foreground/input checks, live replacement
prohibition and no revival of an owner that was actually retired. Source choices
below remain historical alternatives, not mandatory implementation requirements.

Source-only choice requested by manager. No lifecycle helper, retirement policy,
common interface, registry or native execution is implemented by this document.

## Reuse existing objects and guards

1. Startup verifies the pinned native hook root, PID/birth/UID/cwd/SID and selected
   Target. Core-managed run carries only the already selected canonical file via
   the approved LaunchPlan.environment selection. If launch.json exists, reuse
   session._launch_handoff/register checks; never infer ownership merely from
   that file. Direct startup must have its own verified native hook evidence.
2. Call existing register(..., return_receipt=True). Freeze the returned
   RegistrationReceipt.descriptor and derive the original RuntimeOwner from the
   already verified process/runtime plus that returned agent_id. Do not re-read
   the newest descriptor to choose a cleanup owner. Capture original SID, cwd and
   native history origin at this point. Repeated registration for this same
   verified runtime preserves the original label under existing Core rules.
3. End uses that exact frozen owner/source with existing SyncRequest.expected_owner/
   expected_source and stop_workers(expected_owner=..., agent_id=..., session_id=...).
   Stop remains in finally when sync fails. A newer descriptor/owner must cause
   refusal/no-op; it must not become the callback's owner. No CLI parser spawning
   is needed; use existing common services inside the Claude helper.

Concrete shared source: session.register/_prepare_registration/_launch_handoff,
launch.publish_intent/initialized, synchronization expected-owner guards and
workers.stop_workers. Existing generic launch.json binds parent/child OS birth,
previous descriptor digest and requested harness/SID; it contains no Claude
activation epoch. Generic launch.interactive currently observes init/exit and
removes its own intent, but does not keep a Claude callback receipt for End.
Do not silently add a new common foreground finalizer in this adapter task.

## Cross-process receipt storage boundary

Independent Start and End hook processes cannot share an in-memory return value.
CLAUDE_ENV_FILE persists later shell-tool environment, not an immutable later
hook receipt. Existing owners.json retains only current/previous descriptor
proofs in the legacy path; without the original descriptor label/digest an End
cannot safely select its record. A current-descriptor lookup is not a substitute.

Smallest candidate, if manager/reviewer agree storage is necessary: one private
receipt at an exact known path under THIS Target.runtime_directory, keyed by
native OS root birth/boot (not a global lookup/index). Its immutable fields are
only the original receipt/owner/source/origin. A Claude-owned opaque runtime_id
can carry the already selected target and known receipt key for read-only probe
lookup; no public descriptor field, endpoint alias or global registry is needed.
It is a local implementation candidate, not a new product artifact requirement.
No storage code is authorized by the technical description alone.

Serialize first publication/cleanup at that known file, preserve bounded hook
budgets, and publish no admission authority while receipt publication is unknown.
A crash before a complete receipt must fail closed, not rediscover a newer owner.
A delayed End snapshots only this original record. Reused PID/different birth,
foreign target/owner, mixed profile or current descriptor mismatch must not grant
cleanup. Exact crash ordering and safe recovery need source review before code.

## What this DOES NOT solve

A one-way retired marker can withdraw eligibility after an observed End. Its
absence cannot prove that no End/switch happened: native hooks can be missing,
delayed or canceled. Both native metadata and generic launch.json remain the
same OS process through A-B-A. Therefore this receipt/marker choice alone must
NOT turn capture_visible into safe_terminal or prove a current activation.

Ordinary fresh-process startup/resume is different from in-process /clear/resume.
Same-process switching may remain unsupported under the unchanged conservative
Core guard, but a stale original owner must not silently reactivate after ABA.
Do not invent a native epoch, make optional CHANGE-004 universal, or describe
process birth as a per-activation generation. Return this genuine remaining
admission gap before a policy/interface expansion. Cleanup can use a frozen
receipt independently; current activation still needs a justified authority.

The private visible observation at b46cb2b deliberately returns NativeView only.
No public probe/send/launch/configure/history capability is enabled, and no new
native scenario is proposed merely to check another receiver screen. Next native
work must be a separately scoped installed adapter/common-path objective after
its concrete identity/receipt/refusal design is reviewed.
