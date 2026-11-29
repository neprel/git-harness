# CHANGE-009: Pass the selected registration file to activity probes

Status: proposed; independent review and owner approval pending. Do not implement.
Manager: manager/1. Reviewer: reviewer/1. Related implementation: TASK-014.
Date: 2026-11-29.

## Problem

Pi's SDK writer has no verified native session lock or native PID publication.
Core already checks known retained writers for the selected target, but an
ownerless fresh-import probe receives no exact target selector. Different
registration files can share a cwd; deriving the target from cwd or configured
defaults can inspect the wrong registration. Missing selection must remain
unknown rather than being treated as inactivity.

Source question: probes/TASK-014/writer-interface-question.md. Independent source
assessment recommends the optional probe selector rather than a write-interface
change, another store, a global process census or duplicated default lookup.

## Exact interface delta

Append this field after expected_input in the existing ProbeRequest dataclass:

```python
registration_path: Path | None = None
```

Existing positional and keyword constructors retain their meaning. Dataclass
equality/asdict include the new optional field; verify affected consumers. No
Harness method signature, public CLI option, environment alias, public descriptor
field, native protocol or WriteHistoryRequest field is added.

Core forwards its already selected canonical Target.path to probes where it has
that context, including launch/history/delivery/worker/session paths. This is
generic context forwarding, with no Pi-name branches. Do not complete the suffix
again, infer it from cwd/environment or create files during probe. Internal calls
without a known target keep None; existing adapters may ignore the field.

An owning adapter may use the path only to select records. It must independently
reread and validate association of the requested SID/native file/origin with that
target's pending import, checkpoint or owner proof, and check required known
retained/replacement references. An unrelated empty target proves no inactivity.
Caller-supplied facts cannot enroll/repair an owner or authorize cleanup. Live
evidence is active; missing, foreign, changing or unresolved required evidence is
unknown. A Pi ownerless probe with no exact selector stays unknown. Existing
managed owner context must agree with any supplied selector.

## Specification scope

After approval, add this narrow optional context to FEATURE-003 R1 and existing
interface documentation. Its exception to the common-service restriction is only
generic forwarding of the selected target. Existing owner/writer/input/history
guards and the harness package boundary remain unchanged. The LaunchRequest
selector is a design precedent, not prior approval of this new interface delta.

No new registry, callback store, adapter startup operation, native probe process,
writer census, dependency or universal activation requirement is proposed.

## Verification and lifecycle

Verify constructor compatibility and changed serialization/equality consumers;
all common call sites with known targets; two custom files sharing cwd; canonical
aliases; absent/foreign/mismatched selectors; pending recovery/reuse; and unchanged
Codex/Claude/OpenCode behavior. Run portable/package checks and independent review
before a separately scoped Pi native case. This change grants no native support.

Manager synchronizes current specifications and archives the same identifier
after the related implementation is independently accepted. Preserve review and
owner approval history here. Until approval, continue independent Pi source work
and the separately assigned Claude bug correction; no common interface edits.

## Review and owner decision

Pending. No implementation authorization or owner approval is recorded.
