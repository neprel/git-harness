# Minimal source choice for shared tmux delivery

Manager requested bounded source assessment after28e3814. No further native
client, tmux experiment or product change was executed.

## Requirement trace

FEATURE-003 R3 requires verified foreground native ownership, safe idle composer,
literal message bytes, exact post-paste input verification and separate Enter.
It does not require a particular tmux format field. FEATURE-008 R1 permits a safe
tmux fallback. Existing adapter ProbeResult.safe_terminal attestation and shared
pre/post-paste ownership checks stay mandatory; native implementation remains
Claude-owned. No universal optional activation or new interface is required here.

## Actual tmux evidence and choice

Retained3.3a cmd-paste-buffer.c lines65-94 accepts a stored buffer and writes its
bytes through the pane event. With -r it preserves linefeeds. It inserts optional
brackets only for -p when MODE_BRACKETPASTE is set. Instead of querying a
nonexistent field, a sender can place the literal standard opening delimiter
ESC[200~, message, closing delimiter ESC[201~ in one buffer and use paste-buffer
-r WITHOUT-p. Source proves tmux writes that complete frame unchanged, without
application-mode-dependent framing. This is a concrete source-verified tmux
mechanism, not proof that a particular native client safely consumes the frame.

**Recommended next source scope:** assess that explicit framing as the minimal
common implementation candidate. Keep every owner/foreground/idle/exact-input/
Enter check. Retain rejection of message control characters, including ESC, so
message text cannot end the frame early. Remove no real native safety precondition
by aliasing an empty mode value to1. Advertise no native support until pinned
receiver behavior is established. No product edit is made by this recommendation.

The current wrapper's asserted field should not become a new product requirement.
A replacement read-only paste-mode query is not established in the pinned tmux
source, and pane_mode is a window mode rather than application paste state.
A new terminal parser, mode-watching daemon or version search is unnecessary for
this framing candidate and is not proposed.

## Remaining proof and boundary

Explicit framing must be supported by the verified receiving native foreground
composer. The existing Claude observation used conditional-p, so it cannot prove
how an unconditional frame would be consumed with mode flag unavailable. Its
six rendered states can seed conservative exact-input handling, but busy/approval
refusal, actual delivery and owner/race checks remain unverified. Current Claude
capabilities stay empty. In particular this source option is not authorization to
remove common guards before receiver proof or to claim early Enter impossible.

Next work may add only focused source/fakes for the candidate after manager/
reviewer assess this choice. Any native receiver check needs its own concrete
finite objective, exact source preflight, private unmounted Linux Docker/local
mocks/positive audit/denials and truthful cleanup. No native rerun is requested
merely to turn the old footer assertion green. Ordinary fresh-process lifecycle
and private history work remain independent of same-process clear/resume support.
