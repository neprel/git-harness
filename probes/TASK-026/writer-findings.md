# Antigravity writer and Core projection integration — developer/1

Builds on independently accepted Native receiving19a0ef5f/456af888. Native
constructor/selection/current configured send stay unchanged. Public capabilities
remain EMPTY until the remaining whole adapter gates are accepted.

Adapter.write_history now validates the canonical projection, pin/executable,
initialized canonical profile and inactivity, creates fresh conversation/trajectory
IDs, and uses the already verified inactive publisher. Readback verifies the exact
imported prefix and returns its canonical projection. After possible publication,
any failed confirmation is native_import_uncertain; no repeat/delete/fallback.
Uninitialized/active/unverified destinations are definite unsupported before write.
No model is copied into portable/native imported history and no Native client,
provider, service or calibration is started by the writer.

Reuse the existing Claude pattern: stable profile-only opaque read context,
immutable original Native runtime proof in RuntimeOwner.runtime_id, and an exclusive
whole/durable per-session .git-harness-imports/ID.json receipt containing projection
and exact raw-row cursor. This is not a new central registry or process. It is
needed because Core requires saved history contexts to equal later Native capture;
the old process/generation-bearing history_context cannot satisfy that contract.
Original process/birth/home/target/view/generation checks remain in runtime.context;
no Core guard or public interface changes. Receipt data has no model or credentials.

Core already owns pending import/result/completion transactions. Unit tests prove
recorded-result recovery, reuse without another native write, deleted-native
restoration, and no duplicate write after an unknown result. Saved original read
directory restores from opaque context for a later file alias/caller cwd; a live
owner's directory remains fixed. Actual registration followed by Core sync retains
the same stable context and exact imported boundary. Changed prefix, malformed
receipt and missing history retain conflict/inactivity semantics.

The writer's inactivity guard also checks known normal Native clients using the
same HOME, including another workspace sharing its index/cache. Unknown Native
identity/profile blocks before publication. This uses existing process metadata,
not another registry or service. Other HOME/UID clients are distinct.

18 new isolated writer/Core checks plus19 prior integration checks PASS. Full
source verification and Linux/package logs follow. Preliminary writer-r0/r1 logs
retain failures of the stale106-file Pi runtime inventory after the two new
modules; maintained inventory becomes108, without Pi behavior or Native replay.
The pre-alias source full macOS run passes3015 tests/89.83%/100.26s. Final source
adds the saved-directory resolver and two regressions; final QA is recorded
separately, never inferred from the earlier run.29 isolated installed distribution
checks and exact108 wheel/sdist source bytes pass for the preliminary package;
final package/source verification follows.

Remaining Native work: replace the private hand-assembled candidate with actual
Core import/result recovery/reuse, register/resume the receiving TUI, checkpoint
its new suffix through Core, and preserve canonical prefix/no-op evidence. Use
existing private Linux/fixed mock/finite runner and no additional inference at
setup. Current-path busy/draft/ordinary+tmux/config/nested/original-owner exit
requirements are separate remaining gates; old externalAPI proof is not transferred.


## Writer R1 correction

Original reviewer cbe002a3/review_writer_owner.py confirms fc8f0b51 lost the
mandatory original runtime context check on owner-bearing storage reads. Restore
runtime.context before reading a receipt/profile when owner is present; only
ownerless saved history may use the captured read context independently. New
lost-owner-proof regression plus prior ownerless alias/recovery tests pass:
19writer+19integration checks. No weakening of immutable owner checks, no new
interface or authorization. Prior QA snapshots remain qualified; final corrected
source/package/Linux checks follow. Return to original reviewer/1.

## Final corrected source QA and actual Core case

R1 corrected sourceb575e986 independently accepted2fa40d0b. Full3018 macOS
checks PASS/89.84%/96.09s and3018 Linux ARM PASS/89.97%/116.47s;12 explicitly
native tests deselected/no skipped required checks. Ruff/format271 PASS. Final
108-file wheel/sdist exact-source/import/capsEMPTY and29 isolated distribution
checks PASS. Wheel48ccbdb88f753a5eed9d1e7a5c0f02e3aba000aa0634013b597bd044cacbb2d8,
sdist0e9b0d32afb12e5129437514219a4bbe3ac208554631f45f3812aa9a198df4f4 at
/tmp/task026-writer-dist. All QA containers removed and absence verified; Native0.
Preliminary source/count failures and pre-R1 package/QA logs retained as writer-r*.

New490-input writer-case-manifest.json SHA
afeed85072ccd98a2fed692f9314371ced7932c688c8cbb297a14b96049d120c.
writer-preflight.md/core_candidate.py/writer_probe.py use ACTUAL Core import,
recorded-result interruption/recovery/reuse before Native receiving and ACTUAL
Core suffix checkpoint/no-op after reply. Source input is explicitly synthetic
portable fixture, not a TASK015 cross-route claim.347 exact Linux preparation
checks/import/hash verification PASS; Native absent/QA removed. Exact helper also
passes offline real writer/Core/files test. Known synthetic Core receipts/index/
canonical bytes use the existing credential/size export checker. Same45/60/85
private normal setup/current changed model/ONE fixed mock Main; fresh writer-result,
no automatic repeat or uncertain product resend. Existing9b39973a applies; execute
one sourcebound case next. Full026/currentpathbusy/tmux/config/lifecycle remain open.
