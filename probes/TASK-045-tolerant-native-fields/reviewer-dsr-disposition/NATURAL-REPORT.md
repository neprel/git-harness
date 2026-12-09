# Existing Renderer reply — independent feasibility verification

Reviewer reviewer/1. After the earlier general DSR failure/source disposition,
independently executed unchanged test_renderer_dsr_reply.py
SHA256c75dd432d3e3f5f81a6e17386803f53cae22312bf22163c7edc01d94055b2c2c,
redirecting only probe OUT to a fresh reviewer directory. PASS; original and
independent input/reply/frame bytes identical, ZERO Native. The private existing
cat-renderer terminal already generates ESC[1;3R at the original query, while
external cursor after the chunk is20,9 (row10col21). Actual privateTTY read,
not a new emulator, fabricated ACK, delay or additional query. ICANON/nonblocking
changes affect ONLY owned rendererTTY; ECHO/ECHONL/OPOST protections stay set as
previously disabled and original tty attributes are restored on cleanup.

This verifies a usable minimal correction target: consume the existing renderer's
in-order report, rather than independently sampling its final cursor. It does
not establish immediate availability on the first nonblocking read after feed:
the control also invokes existing capture()/cursor() before reading. Production
pump must continue handling an actual later-arriving report without requiring
additional Native output, and preserve existing mode/capability responses. Only
matching requested6n reports should be forwarded, not unrelated terminal replies.
These are the existing request/response semantics, not a new timer/barrier or
public protocol. Inspect concrete patch/ordinary order/chunk controls before
acceptance; no source implementation is approved by this data result alone.

Missing historical raw stream/query count and original buffer/paint/hosted cause
remain UNPROVED. Do not equate this feasibility pass with a fixed cycle or Native
pass. Corestderr capture is not selected as substitute for transport correctness.
Manager selected narrow existing-responder correction/preparation only; no Native
attempt, CI retry/dispatch, source/index action by reviewer. Hosted watch is now
FINISHED with actual manager-requested cancellation,11green/2cancelled/20original
reports/no completed cycles, as separately recorded in hosted-review-48191838550.
