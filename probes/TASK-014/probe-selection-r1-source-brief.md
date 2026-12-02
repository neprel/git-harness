# Proposed CHANGE-009 R1 implementation brief

SOURCE ONLY. The original ProbeRequest field/forwarding is approved. The extra
write field and persisted native creation origin below require independent
review and additional owner approval before implementation.

## Minimum change

Append registration_path: Path | None = None after dry_run in WriteHistoryRequest.
Core supplies its existing self.store.target.path at its single materialize call.
No public option/environment, new store, scan or common history schema changes.
Existing positional/keyword calls retain their meaning; equality/asdict gain the
new optional field. Other harnesses can ignore it; internal calls without a
known selection keep None. Never infer or complete this path from cwd/defaults.

Pi validates the canonical selected file and saves the creation origin in its
already existing opaque import prefix/projection receipt. Core already preserves
that string through pending candidate, checkpoint, recovery and readback. The
receipt continues binding exact SID/cwd/profile/native file, explicit import
leaf, prefix hash/extent and projection. A caller's path only selects records;
positive pending/checkpoint/owner association and native known-writer evidence
are still required. Missing/malformed legacy origin remains unknown, never a
caller-default repair. Codec-only serialization needs no Core file selection.

## Current view versus logical source

For an owned current session, independently validate the selected Core owner
proof and native endpoint/PID-birth/SID/file. This current owner and its captured
receipt govern delivery and cleanup. The import's historical creation-origin
locator cannot grant current-owner authority or stop its old registration.

For ownerless or ended-source inactivity, select the captured creation origin A,
validate its association and check each required retained/replacement writer.
Node death is distinct from view/socket retirement. File sealing alone is never
absence. Any required unresolved reference keeps the result unknown; positive
live evidence means active. Recheck the exact Core proof and history pin around
the observation; no mutations, initialization or model calls in probe.

The first implementation can conservatively return unknown when selected C
differs from captured A. C sharing A's history directory/checkpoint cannot make
B offline, even when C is empty or holds another descriptor. Canonical aliases
that Core has already resolved to A retain A's identity. Cross-file adoption
must refuse before launch if it would lose the original known-writer references;
do not advertise arbitrary retargeting. Supporting a retained logical source
read does not authorize borrowing its former owner's label for current C.

## Why not a generic checkpoint-schema change

The shared canonical index and pending journal intentionally represent a logical
history per parent directory. Adding per-import Target fields there would change
strict neutral index/pending/recovery parsers and old-record compatibility across
every harness. It would still need handling in all recovery/promotion paths.
Passing one optional selection value into the owning writer, then using the
existing opaque receipt path, changes fewer shared surfaces and adds no store.

## Required source verification

- Old WriteHistoryRequest constructors/defaults/equality/asdict; unchanged other
  adapters and generic Core forwarding of exact custom files/aliases.
- A and C in the same parent with shared canonical state. B created under A is
  active under verified A: probe via C stays unknown/active, never offline.
- Missing, malformed, foreign and disagreeing creation origins; no files created
  or owner repaired by lookup. Do not complete a path suffix a second time.
- Live current writer, known replacement, same/different-SID retired view with
  live Node, positive process death, changing proof/pin, every retained reference.
- Real common first import, repeated reuse, uncertain interruption and recovery
  of the same candidate. Verify native prefix before returning projection after
  later turns; no blind repetition, no tail-derived live leaf.
- Separate selected-current-owner and retained-source cases; cross-file launch
  refusal when required origin checks cannot be preserved.

Portable/package/original-review gates precede a separately approved finite
native objective. This proposal adds no native support or native-run authority.
