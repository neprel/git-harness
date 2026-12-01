# TASK-015 owning OpenCode helper registry dispatch correction

The one uninstrumented OC fixture startup also registers and reports actual
public idle, with observer_installed:false, no observation plugin/env and zero
Main/AUX/GET/provider rejections. Forced diagnostic view close/private service0,
runtime unchanged; audit 341292bytes, driver 9.52178s,
export0/remove0/actualabsence retained in native-opencode-uninstrumented-startup/.
Recorder is not required for this fixture mode. The two-event fixture still differs
from r6 actual Claude4; neither diagnostic proves r6's particular failure branch.

## Demonstrated defect and minimal fix

Owning opencode.registration.run supplied only {opencode: pipe_adapter} to common
register. Existing session._prepare_registration requires a fresh old-adapter
probe on every valid Core handoff, even after the old local process is dead.
A different previous harness is therefore absent from the supplied map and is
refused before its owning probe. No product/common ownership guard is wrong or
removed. Manager authorizes minimal existing-registry dispatch correction within
TASK-015; no specification/interface/owner scope gate or new dependency.

Three real-Core/kernel-process regressions reproduce old behavior. Register a
synthetic previous native owner while its actual disposable process lives, then
terminate/reap it. Publish an exact valid handoff to the current bridge's actual
child PID/birth/parent. Old helper fails inactive previous acceptance with
previous runtime is unverified, never invokes the previous adapter for unknown,
and yields wrong uncertainty rather than busy conflict. Original red:
[opencode-registry-before.log](opencode-registry-before.log),3FAIL. This is a
verified source-boundary defect; it is NOT retroactive proof that r6 reached this
exact branch or that every old startup failure has this cause.

Minimal owning helper fix imports existing HARNESSES, copies it and overrides
ONLY its own entry with the exact captured pipe RegistrationAdapter. Use that map
for registration and captured cleanup sync/stop. No mutation of the global registry,
common engine/guards, challenge protocol, budget, native format or capabilities.
Previous inactive now succeeds with saved predecessor SID; unknown and busy still
refuse before publication/enrollment, preserving original descriptor bytes. Cleanup
controls verify full registry plus own pipe override (not an unbound public adapter).
187owning/common handoff/activation checks PASS5.42s; red regressions included.

## Package and verification

Full default3270PASS103.40s/89.85%,16 opt-in Native deselected,51 existing warnings:
[portable](opencode-registry-portable.log). Ruff/format298 files PASS; gitdiffcheck
PASS. [Clean distribution](opencode-registry-distribution.log):29checks PASS from
isolated current source snapshot, clean wheel/sdist/uvx/tool/fake interface checks.
Wheel990bb61a719fcc30a34c707480f505b13f9cf0d4fe4c5ce5faa494deec76958d;
sdistb8238f43b1ba61fd5b3764a02bbe474fb49bae179c0d09aa50890258ea221b06.
All111 current Python/TypeScript runtime bytes equal both archives. Tests remain
outside distributions. Current390 frozen inputs fc650d88c6bd4284ec12a8c19d6dbe4aff8a28bc4bad64d28c5e8aac7b606da8.
Base/data-only image50eda and provision/pins remain unchanged; reuse it with current
source overlay and offline wheel reinstall, verifying390+installed111 BEFORE Native.
Root LICENSE hash fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341 preserved.
Original review covers helper dispatch/red-green/package and qualified countercase;
then SAME finite five-switch cycle, no extra diagnostic/pair or broad Native replay.
No Native execution of the corrected product/package yet; whole015/018 remain open.
