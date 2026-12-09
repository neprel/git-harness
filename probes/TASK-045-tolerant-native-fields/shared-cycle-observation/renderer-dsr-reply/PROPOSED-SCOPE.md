# Minimal fixture correction proposal — NOT implemented

Existing private Renderer query-time reply is usable: SAME synthetic chunk yields
its native tmux-generated ESC[1;3R while later external cursor is10,21. One
ordinary control1P0.14s, zero Native/query injection/sleep/deadline/emulator.
This settles the missing prefix-consumption acknowledgment for this transport:
use the already-generated report, not an inferred current cursor.

Proposed scope: tests/native/claude/channel_controller.py and meaningful ordinary
controls in existing tests/unit/test_claude_channel_native_suite.py only. No
product source, public protocol, other adapter/OS matrix, Core stderr capture or
empty-input oracle change.

1. Keep Renderer's PRIVATE cat-pane TTY input descriptor noncanonical/nonblocking,
   retaining ECHO/ECHONL/OPOST protections. Close it in existing cleanup paths.
2. Read ONLY existing bounded cursor reports from that input; relay their original
   bytes to the same owned Native PTY for its outstanding original6n queries.
   Do not synthesize an external final-cursor response, add a query or forward
   unrelated terminal input. Handle partial available bytes locally/boundedly,
   not a new emulator/generic transport framework.
3. Consume available reports on each EXISTING pump invocation, even when no new
   Native-output chunk arrived. Not-ready means no reply yet; no new wait loop,
   timeout, sleep, polling worker or fabricated position. Preserve query/reply
   count, ownership/status/native input restrictions and original assertions.

After authorization, focused ordinary controls should cover query-time vs later
movement, multiple original queries/order, not-ready/partial bytes without extra
query or response, unrelated bytes and descriptor cleanup. No Native until exact
source review. The original synthetic1F and private-reply1P remain unchanged
historical evidence, not relabeled corrected full-pump success.

Core stderr capture only separates console diagnostics from display. It cannot
fix the demonstrated warning-free DSR error and remains UNAPPROVED/separate.
Historical phase1 query presence/paint, actual Native buffer and hosted cause
remain UNPROVED. No source edit has been made for this proposal.
