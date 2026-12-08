# TASK-042 independent review, round 1

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Source `2055dd671f7a3208a48da54f4e32bdd2a4d6e2dd`;
submission `09ad8223cd99b16890271e0f37d7ad047e6fdf2f`.
Approved CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`.

Verdict: **return to developer/1 for R1/R2 correction**.
Three independent receipt compatibility controls fail despite 2915 focused passes.

## R1 — P2: old Antigravity v1 owner is readable but next callback changes authority

`antigravity/runtime.py:231` unconditionally adds the optional executable path to
the serialized owner runtime ID. `context()` and `current()` can read an old valid
v1 owner/view without this key, but the next `_observe()` creates a different
runtime ID for the same live PID/birth, SID, generation, target, cwd and home.
The ordinary registration path then correctly refuses that different authority
as `live_owner` at Core `_prepare_registration()`.

The [reproducer](repro_receipts.py) creates a valid old-shaped v1 owner/view,
registers it through real Core, verifies it is current, and publishes the next
same-native observation. Re-registration fails with "target belongs to another
live runtime" solely because the optional new field changed serialized identity.
Thus old-format readability alone does not preserve the existing status callback
and repeated-init behavior. The new field still becomes a required authority
upgrade in practice. Task criteria 2/3, the explicit old-v1 preservation request
and FEATURE-003 R6's preserved internal formats apply.

Keep the original valid old-v1 authority stable across an unchanged native
generation. Do not weaken Core runtime-ID comparisons, infer missing path
authority, adopt an unrelated current descriptor, migrate receipts, or restore
the removed byte hash. Add a repeated callback/registration control using the
old-shaped receipt, not only `context()`/`current()` reader controls.

## R2 — P2: Claude observational release metadata becomes authority

`claude/channel_binding.py:72` adds client_version to Binding. The existing
whole-dataclass comparison in `revalidate()` at line123 therefore treats a changed
or newly available release observation as a different native parent scope.
All actual parent/child/PID-birth/SID/cwd/home/target/domain fields may agree,
yet revalidation refuses solely on that diagnostic observation.

Separately, `publish()` constructs a fresh history context with the observed
release, then compares it byte-for-byte against the retained context at line250.
A matching live owner is rejected if only the observed release differs. The
stored opaque receipt must remain immutable, but a diagnostic release change
must not turn it into a compatibility/admission veto.

The reproducer has two controls using the submitted real Core/loopback Claude
channel fixture. Changing only Binding.client_version makes revalidate raise
"captured parent scope changed"; refreshing that same owner's channel raises
"target belongs to another current owner". Both controls fail. No native client
or message admission is involved. Task criteria 1/3/4 and FEATURE-003 R6 require
observational release data rather than admission authority.

Exclude release observations from identity authority checks and retain the
validated existing opaque context when its actual origin/owner agrees. Keep all
real parent/child/process/profile/session, immutable receipt and no-retry guards.
Do not drop entire context validation or rewrite the old receipt to pass.

## Independent verification and scope

- All **61 submitted source hashes** match frozen bytes and exact Git source.
- **2915 tests passed in 50.06s** across all four adapter unit modules, activation
  and affected integration/materialization/route/interface tests.
- Three additional focused compatibility controls fail as above. Preserved
  [raw diagnostic output](receipt-repro.log), [failing testcase records](receipt-tests.xml),
  [2915 passing testcase records](focused-tests.xml) and
  [verification manifest](verification.json).
- Source inspection confirms removal of the discarded Antigravity dynamic binary
  hash/mandatory digest fields. Changed byte positives, real ancestor/entry,
  wrong owner/birth and stale callback controls remain. Pi package-declared entry,
  SDK execPath vs actual process, managed resource and internal schema protections
  are present; OpenCode actual API/DTO/PID/endpoint/history guards remain.
- Final submitted 5107 portable, branch85.6214%, all-four private installed config
  and 111-file wheel proof were inspected as executor evidence. Superseded
  first-/interim- receipts were not used as final verification. No full suite or
  installed-wheel replay is warranted while concrete compatibility checks fail.

## Prior read-only scope assessment, preserved with qualification

Before candidate freeze, manager requested assessment of the WIP Antigravity
per-instance executable SHA. That dynamic value was not the old global allowlist,
but using it as a runtime byte-stability veto imposed an additional constraint:
compatible in-place changes could fail despite the required native contracts.
Hashing the disk path did not prove the already mapped image, and repeated full
file scans added O(binary size) work outside budget checkpoints. New mandatory
keys also rejected old valid v1 receipts. Recommendation was to remove the byte
veto/mandatory digest field while preserving actual entry/path/PID-birth/captured
owner/API checks; technical report observations were not prohibited.

This was a read-only scope assessment, not a native benchmark, implementation
verdict or broader threat model. The final source removes that byte veto. R1 is
a separate remaining optional-path/serialized-authority compatibility defect;
it does not request restoring any binary hash or new proof framework.

Latest native compatibility and fleet readiness remain TASK-044. No native client,
paid inference, user state/configuration, workflow/dependency, publication, push,
Git staging/commit or shared product-code change was performed by reviewer.
