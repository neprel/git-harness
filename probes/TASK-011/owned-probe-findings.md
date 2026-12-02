# TASK-011 private owned terminal capture

b3fce6f composes exact embedded native process facts and the existing shared tmux
foreground/TTY checks with the accepted presentation parser. It does **not** make
the terminal route usable: private probe deliberately remains UNKNOWN with
safe_terminal=false. Public Adapter/capabilities/defaults remain unchanged.

## Concrete code and checks

- Reuse Budget, TmuxTransport._pane/_foreground and ProbeRequest.expected_input.
  Verify current OS PID/birth/uid/exact artifact/explicit embedded args/cwd and
  captured profile when present. Require a Core label and fixed process/SID
  runtime ID. Only direct native pane PID is in this conservative candidate subset.
- Compare socket/pane PID/TTY and flags; refuse alternate/copy/disabled/dead mode,
  invisible cursor or non-bracketed input. Two identical plain/styled frames and
  identical before/after cursor/pane metadata/native process facts are required.
  One shared deadline covers commands and chunked binary hashing. No retry/input.
- Match the exact accepted visible line/full SID/layout. Known visible image and
  atomic-paste labels or dialog-shaped box surfaces refuse even inside transcript
  rows, deliberately permitting conservative false negatives. This is not a
  complete modal detector and absence of markers grants no submission authority.
- Private OwnedSnapshot is only owned presentation evidence. ProbeResult stays
  UNKNOWN; a real shared-send composition regression confirms no load-buffer,
  paste-buffer or Enter. Metadata/process/cursor/frame transitions refuse.
  Retained restored-width row30/cursor21 disagreement remains unknown.

39new mocked/retained-frame checks +96parser checks pass; all94 statements and28
branches of the new module covered. Full frozen2021Mac Python3.13/2021LinuxARM
Python3.12.12 pass/5native deselections/no warnings; Ruff165format/workflow lint/
build/29distribution checks pass. All68 wheel/sdist runtime files equal source;
actual isolated installed import/refusal/config/history checks pass. Exact metrics,
hashes, commands and package reproduction in owned-probe-verification.json and
owned-probe-package-check.py. All checks/containers ended, native0 for this work.
Old8815 native helper evidence remains separately bound; it did not run this module.

## Source-supported limit and stopping point

Pinned composer_layout.rs remote_images_height is min(image-lines,
textarea-height.saturating_sub(2)); selected remote rows suppress cursor but
unselected rows may be clipped. chat_composer.rs::is_empty also checks attachments;
placeholder rendering checks textarea/bash state, not attachment emptiness.
BottomPane::backdrop_with_options may retain the composer behind a centered dialog.
Thus visible placeholder/cursor/Ready and coherent repeated captures are not a
native whole-composer/modal absence signal. New exact official blobs/SHA manifest
and upstream licenses are in owned-terminal-source/; existing parent source is in
active-input-source/. No native code is copied into runtime.

Manager explicitly stopped further validators/unknown-only components after
source verification. This component is frozen; no native delivery oracle, extra
prompt campaign, new framework or safe_terminal claim is inferred. Next source
choice is managed backend-directed native queue versus a real embedded input
signal; see managed-routing-choice.md. No additional validators are being added.
