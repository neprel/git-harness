# Pinned development-channel dialog keys — reviewer/1

Independently inspected exact Claude2.1.295/cfb9dc source in UNSTARTED retained
containers only; reviewer-dev-dialog-*.json retain hashes/offsets/removal, native
invocations0. No actual screen/render/native keyboard test has occurred.

Verified source chain:

- DevChannelsDialog244061650 uses or with confirmLabel I am using this for local
  development, cancelLabel Exit; no cancelFirst/focus override. Its import or at
 244057473 comes from chunk-t5cq2c57.js.
- Shared or230615045 defaults cancelFirst=false and focus=confirm; builds options
  [confirm,cancel], with that defaultFocusValue, indexes not hidden. It supplies
  no input/arming delay for this caller. It delegates to Ge, rather than MCP's
  separate three-choice approval component.
- Ge/Ti230589580..230593000 forwards the focus to select state. Select handler
 230581300..230584000 invokes onChange with focused value on select:accept.
  Numeric handling maps digit to zero-based option index and invokes onChange
  directly for non-input choices when indexes/selection are enabled.

Thus ordinary indexed rendering has1=confirm localdevelopment and2=Exit; confirm
is initially focused. Do NOT reuse MCP approval Up-Up: list navigation can wrap
or transfer focus, and this is a two-choice component. The direct numeric1 handler
provides source-verified selection without relying on an unverified default Enter
binding or arrow count. This report does not claim the alternative tt()/T4n
renderer has identical keyboard/rendering behavior.

Preflight driver can wait for a FRESH current warning dialog, exact two labels
and the displayed indexed1confirm/2Exit layout, then send1 ONCE and wait for the
expected dialog transition. Historical accumulated text alone is insufficient;
record the action and actual resulting TTY. Unknown/alternative layout or absent
transition gets no guessed Enter/Up/number retry; fail with partial evidence.
Separate MCP server approval keeps its separately verified THIS-only choice;
never select yes_all or install a grant/policy setting. No native execution or
consent action is authorized by this static mapping/preparation review.
