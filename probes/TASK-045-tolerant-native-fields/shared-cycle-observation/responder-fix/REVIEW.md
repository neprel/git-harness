# TASK-045 exact fixture responder correction — in-work review request

Exact436-file source2fcabe99bc19abff682d3f5d0c37d49ec872afd1bedf76c706698d1306f0a817,
patch84a2577f54773f1d21f6db11b25345d8a7d97a18e34d0e965e23b5fee7d66450,
two-path inventoryabcfcdcba392c65705b324cca7589f3175a37b52791b55dca00a2307cae96634.
Product111 source files remain exact reviewedec583942/94ab39ff. Only existing
native Claude channel fixture + its existing unit file changed. No source commit
or staging yet; exact shared-index window required before commit. Task stays work.

The original View.pump answered final cursor after whole raw chunk; original
one-query source control1F and independent reviewer reproduction remain unchanged.
Existing Renderer already produces correct query-time reports; private-input
control1P independently verified. Corrected pump relays only those actual reports,
without extra query/current-cursor guess/sleep/deadline/emulator/ACK/framework.

Renderer retains private cat-pane TTY descriptor noncanonical/nonblocking with
ECHO/ECHONL/OPOST protections; VMIN/VTIME0. One bounded read per existing pump,
closed cursor-reply extraction with existing40x120 geometry and bounded unfinished
prefix; ignores unrelated mode/capability bytes. Not-ready leaves prefix pending.
Pump drains on existing calls even without new native-output bytes, preserves
original-query count, original reply bytes/order, and rejects excess/short writes.
Existing NativeFD2/PTY ownership/status/input restrictions, fixed queries and mode
responses, screen/unsent-input oracle, native arguments/mocks/quotas unchanged.
Only private descriptor handling changed; existing cleanup closes it on all paths.
No Core stderr capture, diagnostic suppression, product warning or contract change.

Focused existing fixture/cycle controls151P; actual corrected pump+Renderer ordinary
control1P uses same original synthetic chunk, one query, no further native output:
expected actual reply1,3 while final cursor20,9 zero-based. Two existing pump ticks
allow delayed input report without adding waits. Final exact-byte portable5266P/18native deselected/77warnings/125.01s;
RESULTS/checks record rawcoverage/CI-summary and exact limits.
Ruff check/format, requirements map/nativecollect18 passed. Zero Native/new CI.

Review geometry/order/fragments/delayed/no-new-output, multiple original queries,
unrelated/private mode report exclusion, excess response and cleanup controls.
All initial native diagnostic limits remain: missing historical rawPTYDSR count,
actual input buffer/paint order and hosted cause UNPROVED. This fixes a proved
fixture source bug, not a retrospective cause assertion. Existing cancelled CI
20adapter reports retain their original scope; new Native/CI requires independent
exact-source review and manager coordination. Root LICENSE preserved/index empty.
