# Claude Code integration

## R1 - Native integration

Use one Claude-owned foreground helper for Git Harness run. Launch exactly one
verified native child with the selected canonical registration file, actual cwd
and native home/configuration; use the native requested UUID or
`claude --resume ID`. Verify native PID/birth, SID, cwd/profile/version and Core
launch provenance before registration. Keep the original registration receipt in
memory and use only that owner/source for final sync and worker stop at child
exit; stop is attempted even when sync fails. Do not reconstruct authority from
the newest descriptor. Startup/cleanup are bounded; interactive lifetime is not.
No additional backend, callback receipt store or common finalizer is required.

Merge Python-generated SessionStart/SessionEnd hooks at the native settings path
(default .claude/settings.json), preserving unrelated configuration. Read native
hook identity and cwd where applicable. Hooks delegate to the verified owned run;
an unpaired hook or ambient session ID cannot invent cleanup/registration
permission. Fresh-process resume gets a fresh Core label. Keep conservative
legacy process/SID replacement rules; optional activation ownership is not a
prerequisite. A different SID after in-process /clear must not inherit the old
registration or delivery authority. Document direct-native and switching limits.

Use the official experimental Claude Channels integration as the PRIMARY
delivery path to the existing TUI, with its documented native opt-in and actual
session/owner verification. Do not bypass native authentication or permissions.
The safe shared tmux transport in FEATURE-003 R3 is fallback only after definite
native unavailability/non-delivery; never after uncertain admission. Do not invent a socket protocol or invoke headless
Claude to deliver messages. Native Channels/auth requirements are not bypassed.
For verified fallback, combine current native identity/idle metadata, actual
foreground pane and a stable ordinary input layout with exact text/cursor
coordinates. Known hidden/visible physical cursor states are not by themselves
input authority. Unknown, busy, approval or unmatched input cannot authorize
Enter. After paste, verify the exact original text before separate Enter; an
uncertain outcome is never retried. Native queue support is not implied by
fallback delivery or busy refusal.

Read/write native JSONL through adapted reference codecs; never rewrite live
transcripts. Preserve captured native origin, validated cursor and imported
prefix/projection. For a fresh ownerless import, require the exact captured
origin/layout, validated sidecar and sealed full native prefix together with a
bounded stable snapshot of published matching-SID and known replacement
references. Live evidence means active; malformed, foreign, changing or
unresolved evidence stays unknown. Exact known-reference absence can establish
inactivity at that observation; no hypothetical global writer census is required.
Do not cache this result after native extension or infer it from the sidecar or
missing PID alone. Preserve common retained-writer and history/launch guards.
Verify common import admission, same-candidate reuse/recovery, native loading of
ordered prior context, a new turn, exact prefix preservation and finalization.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Fail closed when identity, liveness or delivery safety cannot be established. Document unsupported features; do not advertise unverified behavior.

Verified TASK-012 scope: Claude Code 2.1.295 on Linux aarch64, isolated Docker
and local mock providers. Ordinary owned lifecycle, safe tmux delivery and
imported-context continuation are verified. The tested input recognizer uses
its ordinary 120x40 layout; unsupported layouts stay unknown rather than gaining
a public input requirement. Direct native admission/queueing, other platforms,
native nested integration, all cross-harness routes and hosted release gates
are not accepted by this task.

The accepted TASK-012 delivery evidence covers the owned tmux fallback, NOT the
required Channels primary path or arbitrary plain-terminal attachment. TASK-027
tracks that remaining requirement. Preserve TASK-012's actual acceptance and
history; do not describe the fallback as completed native Channels support.

### First-release checkpoint scope

Owner clarification2026-11-30: the product has not been released and there is no
released-user checkpoint history to migrate. Do not implement migration of the
internal development checkpoint format v2 to v3. Channels acceptance uses current
v3 history. Existing ordinary v2 behavior and refusal of ambiguous old prefixes
may remain; no further legacy migration or common lineage change is required.
This concerns internal development checkpoints; native cross-harness session
import/export remains governed by FEATURE-005.

## R3 - Package boundary

Implement the common Harness interface in harnesses/claude/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Construct managed hook entries as Python dictionaries in the adapter. Merge them into the user's settings.json; do not package a JSON template. Keep any necessary executable helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Test the configure method from an installed wheel. Verify that it preserves unrelated user settings and hooks at the native path specified above.

