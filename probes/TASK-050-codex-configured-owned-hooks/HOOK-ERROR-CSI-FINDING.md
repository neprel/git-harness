# TASK050 bare-branch source finding

Developer/1 SOURCE/CONTROLLED-only. Frozen440 f4382fd6/source7fdef005 remains unchanged. No test suite, Native/model, CI or source/index action. The current Mac export contains a header and bare branch; its actual raw TTY is unavailable, so its missing-detail cause is UNKNOWN.

## Definite collector losses

Actual current hook_error_text AST plus actual pure sanitizer, in-memory synthetic strings only: `hook-error-csi-controlled-facts.json`.

- Normal and SGR-styled branch/detail retain UsefulUnknownError errno13.
- A branch followed by CSI1C and that same reason produces exactly the current three-line export, ending in bare `└`. The collector replaces the cursor escape with a newline; the following unindented reason fails the detail-shape check, terminating collection.
- CSI5G has the same demonstrated loss. Two consecutive cursor escapes create an empty segment after the accepted branch, so even a subsequent indented reason is lost. A single cursor boundary followed immediately by four spaces happens to retain the reason.
- The collector returns its first recognized block. An earlier partial header/branch prevents a later complete header/detail from being considered. No merging is needed to demonstrate this independent loss.
- The existing erase-line counterexample remains unattributed. Simply stripping all CSI would again join erased text; that is not a valid correction.

These are definite information losses for supplied bytes, not proof those bytes appeared on Mac.

## Native can render an empty branch

Exact [rust-v0.177.4 HookCell source](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/tui/src/history_cell/hook_cell.rs), preserved unchanged in hook-cell-rust-v0.177.4.rs, SHA2566f0b4ee4fb089261eb18e6fde2abc5e88871327931a8c62a700490f5e656f9ff. Actual file lines272-342 select the failure header and render non-Warning/non-Context entries. Lines390-402 split entry.text on newline and always prefix its first component with the branch. There is no empty-text guard. For an Error entry with empty text, the rendering function therefore permits a header plus an otherwise empty branch. A leading newline similarly permits an empty first branch followed by an indented continuation. This establishes renderability, not that a real engine emitted such an entry on Mac. Controlled direct Python models of these Rust statements are recorded separately from the executed Python collector; no Rust execution or Native observation is claimed.

## Proposed minimum before another run

Keep the same original marker/StartEnd0/functional assertions, ready-only drain, sanitizer/H1/H2 privacy and8line/2048byte export bounds. In the existing collector only, recognize bounded forward horizontal cursor padding (CSI C, within the fixture's120-column width) between a verified feedback branch and same-row detail, instead of treating that padding as a new row. Continue treating erase, backward/absolute/vertical motion and unknown controls as boundaries; do not normalize every CSI to a space or add a terminal framework. This fixes the demonstrated CSI C loss but does not promise to recover detail separated by arbitrary terminal operations.

Scan complete candidate blocks before returning: prefer a block containing actual adjacent detail over an earlier bare header/branch, retain the bare fallback if none exists. Do not combine text across candidates or infer shared event/handler identity. Add only focused in-memory collector/exporter controls for forward padding, consecutive boundaries, early-partial/later-complete, genuine empty-entry fallback and unchanged erase/quoted/privacy counterexamples. If broader coordinate reconstruction is requested, its exact need/scope must be established separately; no actual Mac sequence presently justifies it.

No code change or further run is authorized by this finding. Either a collector boundary loss or legitimately empty Native entry is possible; public evidence cannot choose between them. Source-qualified diagnostic repair needs manager authorization and independent narrow review before hosted sequencing. Task WORK; prior hosted BLOCKED and causes UNKNOWN remain.
