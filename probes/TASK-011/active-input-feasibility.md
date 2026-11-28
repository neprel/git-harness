# TASK-011 existing TUI identity/input interfaces — source feasibility

Result: an existing display interface supplies the current displayed thread UUID;
there is no complete ready-input probe in the inspected exported interfaces.
The useful candidate is the configurable **statusline**, read from a verified live
TUI pane. It merits a bounded rendering observation before implementation. No
product/default change, new daemon/framework/API or native launch was performed.

All new source is official Codex at360319d8dee62d87e2d59fc0c21805d79519cfed.
active-input-source-manifest.json records exact URLs/Git blobs/SHA256; local
verification checks every downloaded blob. Directory listings are bounded to the
TUI source directories inspected, not an assumed complete repository search.
Unmodified LICENSE/NOTICE copied from the previously verified same-pin snapshot
accompany the source. Root owner LICENSE is unchanged.

## Existing interface inventory

| Interface | What pinned source exposes | Use / limit |
|---|---|---|
| tui.status_line thread-id (alias session-id) | StatusLineItem::SessionId reads ChatWidget.thread_id as the full UUID string | Useful current displayed-ID candidate in live footer; narrow/hidden/truncated/overridden footer must be unknown |
| tui.status_line status | Ready, Starting, Working, Thinking, Waiting from run_state_status_text | Compact run label; Ready alone does not attest no modal, attachment, queued input or partial draft |
| tui.terminal_title thread-id | Same ID source but explicitly truncated to32 characters | UUIDs are36 characters; title alone cannot supply the exact full ID |
| OSC7501 | state idle/working/blocked/done/error/clear, app=codex, optional block kind permission/question/auth | Actual displayed-state signal; no SID, composer text, attachment count or callback generation |
| OSC21337 | Coarse iTerm status/indicator and bounded detail | No exact SID/input surface; terminal-specific, not a new required platform |
| Existing daemon thread/read / thread/loaded/list | Native backend status, SID/cwd/path/version, whether backend accepts direct input | Existing installed metadata client stays useful; fields do not identify the current TUI composer or its OS PID |
| Internal composer methods | is_empty checks textarea, bash mode and attachments; ChatWidget also excludes paste burst | Rich ready-input truth exists inside TUI, but these are Rust methods, not an inspected external RPC or hook payload |

Source trace in active-input-source/:
- bottom_pane/status_line_setup.rs: SessionId/thread-id declaration.
- chatwidget/status_surfaces.rs: status_line_value_for_item(SessionId),
  terminal_title_value_for_item(SessionId), run_state_status_text and
  desired_program_status.
- terminal_program_status.rs: SetTerminalProgramStatus::write_ansi.
- bottom_pane/chat_composer.rs: is_empty, render_with_options; bottom_pane/mod.rs:
  renderable_for_views and program_status_blocked_kind.
Existing pinned protocol common.rs/thread_data.rs and cached native queue source
provide the backend-side comparison. Remote-control pairing/client APIs are not
ordinary local TUI ownership/input attestation established by this inspection;
no pairing, auth or remote infrastructure work is proposed.

## Why the footer is useful, and why Ready is insufficient

Statusline SessionId uses the displayed ChatWidget.thread_id, not arbitrary
thread history or daemon loaded/list. Its value is not pre-truncated like terminal
title. Configschema supports ordered tui.status_line items, so a private fixture
can request only thread-id and status without adding code or a native service.
The footer renderer can truncate with ellipsis when narrow, animate transitions,
show flash/hint overrides or disappear under another view. Absence/truncation is
not a match. Source supports this candidate in both embedded and managed TUI
rendering; it does not require choosing a new launch default.

run_state_status_text returns Ready from task/status buckets, while blocked modal
handling is separately present in desired_program_status and BottomPane views.
The composer is sometimes replaced by an active view; centered overlays may show
a backdrop. Its visible arrow can be dimmed when input is disabled, shell mode
uses a different prefix, text can scroll, large pastes can be placeholders, and
attachments are independent of textarea emptiness. Therefore UUID+Ready+one
apparently blank row cannot be promoted to safe_terminal. A valid narrow terminal
probe must establish the actual native composer and whole expected input state,
rejecting unsupported displays; only native observation can qualify that parser.

OSC state is emitted to the terminal and cached/deduplicated. An old captured done
escape is not a fresh query of the current application. No source here exposes
an external composer-text/is_empty request. This is a bounded negative finding,
not a proof that no native interface exists elsewhere or in another release.

## Managed queue is a separate route

Exact backend-directed queue admission does not require foreground TUI SID or an
empty composer. FEATURE007 allows it on a verified live thread/version, with idle
wake/busy and uncertainty checks. Existing metadata/queue evidence may be reused
for that route once exact Core/native owner binding and receipt checks are solved.
Do not impose the terminal parser on every future native transport.

The managed association gap remains: initialize/thread metadata does not return a
TUI PID or pane; canAcceptDirectInput describes app-server acceptance for a loaded
thread, not the focused widget. Managed hooks capture the daemon environment and
have daemon parent. The statusline could associate an already verified TUI pane
with its displayed SID, but initial exact Core child/selected-file mapping to a
managed hook is not established. Do not copy a daemon's old selected path or use
latest descriptor text as that mapping. No process census/registry/broker is
proposed to conceal this gap.

Embedded mode already provides native direct-TUI parent and caller environment
for the two fresh-process observations. It has no observed control socket and
queue is source-unsupported. Footer-based active SID is a plausible missing view
check for a tmux route, still conditional on readiness and owner binding. It does
not solve same-TUI A-B-A callbacks: displayed SID A after return does not identify
which A activation an old End callback captured. Existing conservative refusal
is sufficient where exact runtime identity is unknown; no universal generation
framework is required.

## Smallest next proof objective for manager coordination

One read-only rendering/admission-feasibility observation in an isolated native
TUI, with no product registration, delivery, queue, mode default or config change:

- Use the same pinned client/image/foundation, private homes and fixed local
  Responses provider. In the private native config only, set tui.status_line to
  [thread-id,status]. Preserve ordinary native trust consent.
- Observe the exact full footer ID after a fixed turn and compare it to the owned
  native rollout SID; retain a native screen/cursor capture at adequate width.
- Type a known synthetic **unsubmitted** draft, capture it, then remove only that
  fixture draft with normal UI editing. Confirm a candidate empty-input check
  refuses the nonempty case. Do not paste/submit a product message.
- Inspect a narrow/hidden footer as unknown, rather than prefix-match an elided
  UUID. Retain full raw terminal evidence and source-qualified assertions.
- Use an existing disposable test tmux only if the image already supports it and
  its confinement/audit path is verified. Do not access host tmux or add a package/
  image/dependency without coordination. A raw PTY-only capture can qualify native
  rendering but cannot claim the shared tmux probe has been tested.

This is an objective, not an authorized frozen fixture or native run. If the
narrow rendering result cannot establish composer/modal/input state, stop at
qualified unsupported/unknown; do not escalate to a helper daemon or broad matrix.
Switch/approval/busy and post-paste verification are later concrete controls only
if this initial terminal feasibility succeeds and manager coordinates them.
Same-process old callback semantics remain a separate integration gate.

## Implementation boundary

No public capability is enabled. Configuration may eventually report missing
required display settings or unsupported layout while preserving unrelated user
configuration; this source finding does not authorize forcing statusline/title
settings during config. A reviewed supported terminal route would use the existing
TmuxTransport foreground/process/pane checks and pre/post-paste verify callback,
not a harness-specific tmux implementation or common API addition. Existing
private metadata/history/config work remains separable within its approved scope.

Directory provenance clarification: active-input-root-directory.json lists tui/src;
active-input-tui-directory.json lists its tui/ child. The first local root listing
used the same filename as that child and was overwritten during collection before
commit. Root listing was recaptured at the same immutable commit and its top-level
blob IDs rechecked against the source manifest. No source bytes or conclusions
changed; the child listing remains unchanged.
