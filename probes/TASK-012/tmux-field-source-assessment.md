# tmux3.3a field contract: source-only assessment

No new native or tmux process was invoked. Exact primary source is saved in
`tmux-3.3a-source/` with URLs, SHA256 manifest and original ISC notices.

## Finding

The pinned upstream3.3a format.c has no bracket_paste_flag registration or
MODE_BRACKETPASTE format callback. Its pane_mode callback returns the name of
an active tmux window mode (for example copy mode), not the application's paste
mode. Therefore no similarly named field substitution is justified.

cmd-paste-buffer.c lines75-76 and93-94 writes opening/closing delimiters only
when both -p and screen MODE_BRACKETPASTE are set. The man page describes that
same condition. A requested -p is not an unconditional bracketed paste. This
explains why the unsupported format's empty native observation cannot authorize
shared fallback. It does not prove the application's mode was off.

Primary sources:
- https://github.com/tmux/tmux/blob/3.3a/format.c
- https://github.com/tmux/tmux/blob/3.3a/cmd-paste-buffer.c
- https://github.com/tmux/tmux/blob/3.3a/tmux.1

Product tmux.py deliberately refuses a value other than1. Keep that check and
all foreground/ownership/exact-input/Enter rules. No common code was changed.
A source-only spot check of official3.4/3.5a/current-master format.c likewise
found no bracket_paste_flag; do not assume a routine version bump supplies it.
Only3.3a sources are retained here because they match the selected fixture pin.

## Minimal options for manager

1. Retain fail-closed unsupported tmux fallback for the observed pin. Use the
   six captured composer states as limited feasibility input only. Continue
   independent Claude work that does not require claiming safe terminal delivery.
2. If tmux delivery is required for acceptance, coordinate a narrow shared
   transport correction only after identifying an actual read-only source of
   paste-mode evidence. This is a common transport prerequisite, not a Claude
   format alias or a reason to relax unknown into safe. No such replacement
   mechanism is proved by this investigation. Existing approval/ownership and
   exact-input gates still need their own native delivery evidence.

No policy change, new framework, native campaign or owner exception is proposed
as an implementation detail. Material unresolved delivery interface goes to
manager before expansion. Claude lifecycle ABA/Channels limits remain recorded.

## Offline footer correction

Native capsule at executed f0297c9 remains FAILED in its original report and
source-binding/native hashes. Current source corrects only the final empty-list
comparison from provider_rejections==0 to provider_rejections==[]. The actual
final assertion AST is now tested on stored raw values; the original report
bytes/result are verified unchanged. Negative fakes reject any recorded model
POST, nonzero request count or nonempty rejection list. All13 focused source
fakes pass (`tmux-composer-offline-correction-tests.log`). Current source hashes
are separate in `tmux-composer-offline-source-binding.json`; no new native run.
