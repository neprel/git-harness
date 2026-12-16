---
id: CHANGE-013
title: Simple backward-compatible hook invocations for every harness
status: applied
approved_revision: 27436c12bf8f553770f0f3ed2b4f319d150f643a
base_revision: 7f34bbe3a577287cc72425e1553ad3b749108b4a
---

# Purpose

Generated hooks currently embed installed Git Harness version/path/hash guards.
An ordinary package upgrade invalidates them before the lifecycle handler runs.
The owner explicitly decided to remove these bindings and keep hook invocation
simple and compatible across updates for every supported harness.

## Scope

Codex, Claude Code, OpenCode, Pi and Antigravity generated command hooks and
Git Harness callback commands in native plugins/extensions. Native plugin logic
continues to implement the existing lifecycle/transport contracts. No new public
command, transport, service, dependency or generic compatibility framework.
Unrelated private owned-launch helper validation remains outside this scope.

Owner will manually remove old generated integrations and rerun config. No old
inline-script migration, wrapper, history migration or owner-state editing.
Existing target/session/owner checks, native consent, stdio, delivery/history and
command error behavior remain; no timeout or startup contract change.

## Changes

Complete proposed replacement files are under git-harness/ beside this file.

| Artifact | Operation |
|---|---|
| specs/current/git-harness/FEATURE-003.md | modify |
| specs/current/git-harness/FEATURE-006.md | modify |
| specs/current/git-harness/FEATURE-011.md | modify |
| specs/current/git-harness/scenarios/FEATURE-006-compatible-hooks.feature | add |

The scenario path is absent at base. Base SHA256 for modified current files:

- FEATURE-003.md: 5508d823920f83fde2ac584584c2959f1f23a20bdccfe08a05d291fd46a57911
- FEATURE-006.md: 90b2575820221780dbad93e8356163bc6c2908952530e64cac61a889790a38df
- FEATURE-011.md: 91e63142d69ee7ef59e9fb61a1613efeeda6f065c67046ec5860ce8c1bc7b152

## Design

Reuse installed executable/module entry points with normal quoting and stable
callback arguments. Remove the installation fingerprint from hook admission,
including checks currently hidden in rendered plugin comparison. Keep adapter
semantics in each adapter and share only the existing invocation mechanics.
Do not replace the inline guard with a new dispatcher, version registry or
external helper process. Code remains small; no public interface expansion is
needed by the confirmed requirement.

## Verification

Independently inspect all five emitted callbacks and their actual entry points;
prove no inline programs or package release/hash checks remain on the hook path.
Exercise supported old/new event forms and package updates without regeneration,
including actual installed entry points. Preserve selective merge and original
native/lifecycle/history/ownership assertions. Required Native execution uses
latest harnesses only on isolated Linux Docker/hosted macOS and local mock APIs.
No paid inference or owner-client execution. Record meaningful limitations; no
blanket historic-version matrix, flaky wall-clock assertion or test-only success.

## Decisions

Discovery is complete from the owner's explicit decisions: no version/hash
bindings in hooks; a single simple launch command; backward-compatible hook
contracts; applies to all harnesses; owner deletes old hooks and reconfigures;
keep implementation KISS/SOLID. No material product question is unresolved.
These owner decisions authorize the stated requirement change. This draft needs
independent verification before manager implementation sequencing. Any proposed
material expansion must return to the owner; do not request the same decisions
again or infer authorization for unrelated private helper/startup changes.
Preserve all archived changes and released evidence. TASK-051 separately diagnoses
the failed supervisor startup and swallowed error reason; it does not grant a
startup timeout change or live recovery. TASK-052 will implement this change
only after its requirement review/manager grant.


Manager disposition: direct owner decisions approve these semantics. Independent
reviewer verified the five-file draft without material findings; accepted content
is at approved_revision. No additional product requirement or repeated owner
confirmation is needed. TASK-052 implementation follows the bounded grant;
current contracts remain unchanged until application preconditions are met.


Manager terminal disposition2026-12-16: APPLIED exact four artifacts from approved_revision after TASK-052 manager closure and independent final acceptance at85c5afde/canonical58290, required CI49775640083 all13 successful jobs/22 complete reports. Modified current files matched base and added scenario was absent; no conflict or content revision. All approval/review history and earlier archives preserved. Norm directory contains no existing artifacts to reconcile. Release sequencing remains separate; owner will manually reset old generated integrations and rerun config.
