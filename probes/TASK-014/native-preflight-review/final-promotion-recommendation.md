# Minimum final TASK014 promotion recommendation

Reviewer/1 assessed current003/005/006/010, task criteria, public Adapter/
ManagedAdapter and shared delivery contract after actual reconciliation PASS.

Capability.SEND describes the implemented operation, not a promise of accepted
receipt. FEATURE003 explicitly permits accepted/unavailable/unsupported/deferred/
uncertain results; FEATURE010 requires accepted only after successful admission.
Current Pi API discards the async Promise, so correct verified send mode remains
UNCERTAIN/exit5 even though actual ordered idle/busy/new-context delivery is proved.
It performs native invocation, not Unsupported (unlike Claude's native SEND).
Therefore all7common methods may be declared supported for the exact verified
LinuxARM/Pi0.80.6 build, with SEND's always-uncertain admission limitation explicit
in docs/check output semantics/tests. Do not manufacture accepted or retry/fallback
once invocation could have occurred. No new admission-ack requirement is justified
by existing specs. Alternatively silently excluding SEND would underdescribe the
verified implemented operation. Other platforms/builds/attachment modes remain
unclaimed; do not infer Windows/macOS/native terminal fallback support.

Final required code/artifacts are narrow: public platform-gated capability/tested
version metadata; remove stale source-candidate wording; precise lifecycle/nested/
resume/uncertain-send limitations and evidence links; reusable opt-in native
acceptance under works/tests/native/test_pi.py using existing foundation. Promote
accepted actual oracles/controllers to CURRENT runtime imports/build/resources,
not a historical product archive/wheel/passing JSON assertion. Cover same lifecycle/
owner/queue/restore/context/canonical/finalizer objectives and bounded cleanup/
provenance using existing harness patterns, not a new framework. Preserve historical
probe bundles unmodified. Source/fake parity/collection checks can verify promotion;
no repeated native/model loop solely for moving tests or capability metadata.

Then final review of exact source delta, appropriate portable regression suite,
Ruff and installed-wheel/sdist/runtime-resource checks at1.0.0, with platform/
version-qualified public capability tests. Broaden checks only for material new
behavior; no unapproved runtime feature/interface/dependency expansion. Manager
coordinates final task submission; whole-task acceptance follows independent
review, not this recommendation. TASK018 matrix/release gates remain separate.
No new native/model execution is authorized here.
