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
