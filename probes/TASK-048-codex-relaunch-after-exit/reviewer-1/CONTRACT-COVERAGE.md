# TASK-048 preliminary contract and coverage review

Reviewer/1, exact source HEAD e07c001b90036ef0188b34a3c12766fe67f6b094. Read-only source/test review; no owner-state reads, Native invocation, test execution or implementation change. Developer exact diagnosis pending; no acceptance/rejection or root-cause claim.

## Existing obligations

FEATURE-007 R1 requires owned foreground native app-server/TUI, saved-SID fresh-owner resume, captured origin/history and native writer exclusions, guarded final sync/worker cleanup. Endpoint loss or process death alone does not prove a separate writer inactive. R2 requires tested behavior and fail-closed uncertain identity/liveness. FEATURE-003 R1 separates opaque history locator from authority; R6 permits missing optional/extra fields without losing supported behavior and preserves diagnostics boundaries. FEATURE-004 R3 keeps unknown distinct from confirmed offline and guards worker ownership. No spec authorizes clearing owner/history state, blind reconnect/retry or turning every storage error into offline.

## Exact refusal path

launch.inactive accepts only ProbeResult.available False, liveTrue conflicts, None becomes uncertain_owner/native activity is unknown. OwnedAdapter.probe verifies native origin/binding and owner lifetime; unknown owner cannot fall through. Dead/no owner then calls storage.read (including captured home, exact-session index/path/header/cursor/source checks) before writer_active. MissingHistory refuses. APIError/GitHarnessError/OSError/ValueError/RuntimeError/psutil errors collapse to UNKNOWN. Thus missing socket/process and empty diagnostics cannot locate the failing predicate. Preserve exact exception category and predicate in bounded diagnostic evidence without transcript bodies or secret values.

## Existing coverage and limits

- test_codex_owned_runtime: synthetic imported source/no namespace yields offline without creating locks; real Python SID flock blocks cold launch and unlock permits it; busy coordinator yields unknown; dead owned PID plus held writer stays active; unknown process never reaches cold read; symlink/incomplete namespace remains unknown/unrepaired. These do not use the owner source that failed.
- test_codex_storage: exact index/path/cwd contradiction, unknown UUID, malformed index, replacement/truncation, captured-home routing and absence receipts tested. Existing rejection tests do not establish which branch failed for the owner.
- Generic test_run_command saved-session uses fake alpha adapter; preserves session/environment and fresh Core label. It does not exercise Codex storage/writer interplay.
- Native Codex controller runs A through messages and finish, then resumes same SID with new owner and verifies stale original finalizer cannot stop successor. Separate zero-turn B intentionally has failed final sync and demonstrates absent cold history/context retained, but does not attempt B resume. Therefore existing green Native coverage does not prove immediate no-message run/exit/run. This is a coverage limit, NOT a diagnosis of this incident.

## Disposition pending diagnosis

Obtain developer exact failed predicate/exception first. Then compare minimal adapter correction to these existing obligations and add only a meaningful regression at the failed boundary plus relevant live/unknown/storage negatives. No blanket offline-on-error, new recovery policy/protocol/dependency/deadline or generic security expansion. A current-source corruption or unsupported essential field must remain distinguishable from optional native data. Session/context/history must be retained; no destructive workaround is authorized.

## Developer exact diagnosis received; independent boundary disposition

Developer's bounded read-only finding: storage._locate raises HistoryConflict with “Codex history has no verified path or exact-session index entry” before writer_active. Captured origin validates; known owner dead, socket absent, native.history_path None, import sidecar absent, exact SID state_5.sqlite row absent, no exact-SID filename in sessions/archived. Coordinator is regular/empty; SID lock absent; writer lock observation had not yet been performed. Reviewer did not duplicate private owner inspection and attributes these facts to developer evidence.

The existing registration unit test explicitly permits an idle ready root with history_path None without prompting/turn generation. This proves registration compatibility, not durable same-SID resume after server exit. Native source release observation is informative only, never an allowlist gate.

**Two distinct predicates:** verified no active writer does not establish a resumable saved native SID. A narrowly verified absence receipt with valid captured origin and required writer checks could support an activity conclusion; the current generic storage HistoryConflict alone is not that receipt. Never catch all storage/conflict errors as offline or erase the old registration/history.

Follow-through inspected: launch.prepare keeps saved SID when history disabled; codex.launch._route uses captured origin, codex.launch.run adds remote `resume SID`, owned.root requires the exact requested SID. Therefore merely returning availableFalse at the current failing probe does not establish successful run/exit/run. An isolated regression must demonstrate downstream exact-SID behavior, or the disposition must truthfully distinguish an unresumable native context from uncertainty.

Adjacent existing FEATURE-005 R5 governs missing native history: report no history when no canonical copy exists, never silently start fresh/discard context, resume each harness independently when history disabled. Existing generic enabled-empty-missing regression refuses launch rather than fabricating a new session. Any proposed automatic fresh-SID fallback is outside this review's authorization. Manager/developer notified through native messaging; no implementation authorization or acceptance verdict issued.

## Owner-confirmed empty session; bounded feasibility research

Manager relayed the owner's confirmation: the native window was opened and exited without sending a message. Combined with actual missing exact-SID storage and developer writer_active False, this supports this incident's zero-turn interpretation. It does not make absent history a general proof of emptiness, and does not authorize reviewer state mutation.

Primary upstream corroboration (read-only web research, not an executed Native test):

- https://github.com/openai/codex/issues/42099 — upstream issue reports app-server zero-turn threads lacking persisted rollouts and failing resume since0.151. A Dec11 comment reports the behavior on0.175/0.176 even without restarting the backend. Its suggested persist/flush RPC is a requested remedy, not evidence such an RPC exists. Issue status open when read.
- https://raw.githubusercontent.com/openai/codex/rust-v0.165.0/codex-rs/app-server/README.md — initial Daybreak preference section says an unused thread may not survive restart. This is compatible with the owner observation, not a durability contract or runtime-version gate.

Preferred feasibility direction: preserve the same native SID through an actually supported official non-inference persistence operation, if developer can substantiate one without guessing RPCs or turning metadata preferences into durability authority. No dummy input, headless turn, native-file fabrication or hidden backend startup by probe.

If native same-SID persistence is unavailable, existing F001 R2 “start or resume” does not override F005 R5's explicit no-silent-fresh/context-preservation rule and F007 R1's requested-SID bootstrap. A future automatic new-SID rule therefore needs explicit bounded owner clarification of these affected requirements, rather than treating a missing path as permission. The clarification would need an observable fresh-empty result, a valid way to prove no conversation is discarded, unchanged live/unknown writer guards and retained prior state. It must not infer emptiness solely from absent files/index or introduce a generic recovery service/state-reset command. No such requirement or implementation has been authored/approved by reviewer.

For this already-ended incident, an explicitly chosen new empty session can be proposed separately because the owner has confirmed zero messages. Manager/developer must present concrete non-destructive recovery preserving original registration/proofs/history before any action; reviewer does not authorize original-state changes. Permanent repair still needs meaningful run→zero-turn-exit→run downstream acceptance and existing nonempty saved-SID regression, not just a changed check result. No stop-at-refusal recommendation: pursue the supported native-persistence feasibility first, then a narrow explicit owner decision if unavoidable.
