# Exact normal CI47310524004: FAIL

Exact source `23258c86d1431eba2a08ee1278c2eee6a9a269d4`, push/main,
attempt1. Thirteen completed jobs: eleven succeed; macOS/Python3.11 and macOS
Native fail. No retry, manual duplicate, standalone Native or Release was run.

All12 artifact ZIPs and13 completed logs retained once in private0700 directory
`/tmp/task016-main-232-ci-private`, files0600. All22 closed report JSON files are
byte-for-byte original ZIP members; hashes/lengths/modes verified in
[sealed verification](sealed-verification.json). The completed Mac311 log was
fetched once before interruption and reused by exact SHA/length without refetch.
Collector `/tmp/task016-save-main-232-ci.py` is FINALIZED: NEVER execute again.

## Results

- Linux portable Python3.11/3.12/3.13: each4797PASS,24 deselected,0skip.
- Mac Python3.12/3.13: each4803PASS,18 deselected,0skip.
- Mac Python3.11:4802PASS/1FAIL/18 deselected/0skip,332.05s. Exact failed node
  `test_opencode_missing.py::test_absent_row_never_bypasses_busy_or_existing_view_rules[False-current]`:
  assertion237 expected availableTrue; actualNone/UNKNOWN, reason
  `native backend or binding is unverified`. Underlying caught exception is not
  retained, so budget/host timing is a source lead, not a proved historical cause.
- Four pinned version jobs and workflow lint PASS.
- Linux Native all12PASS: Codex1/Claude3/OpenCode4/Pi1/Antigravity2/cycle1.
- Mac Native10PASS/2FAIL: Codex1PASS154.31s; Claude2PASS/1ChannelsFAIL332.79s;
  OpenCode4PASS112.16s; Pi1PASS58.03s; Antigravity2PASS151.88s; cycle1FAIL142.19s.
  These counts remain tied to current selected nodes and source assertions;
  there are no fabricated per-oracle receipts.

## Source-qualified failure observations

Claude Channels: closed TimeoutExpired at subprocess.py1253, controller_exit1,
stagechannel_wait, lastwait_call_line651 maps exact channel_controller.py to
`self.wait(transitioned,8)` after one local-development consent action. This is a
retained last checkpoint, not proof that this call itself blocked to outer timeout.
Selection observed; metadata status1/types_okFalse, existing fixedidentity matches
true; no helper capture lines, main_after_controller0. No raw metadata is exported.

Shared cycle: TimeoutError at cycle_controller.py367, wait_call_line529 maps to
first Antigravity Ctrl-D confirmation wait (`press ctrl+d again to exit`),
operation_deadline20. Last cached probe Antigravity availableTrue/idle;
5cycle phases/4main/0aux/0providerreject, forcedcleanupTrue. Last frame fixed
label `?forshortcuts`, rows unavailable; this does not establish root input cause.

All validation passed; all required acceptance gates did not. TASK016 remains
WORK and release is blocked pending original independent assessment and scoped
correction. Old39/d7/f52 failures remain unchanged. Codex now has completed Mac
and Linux positive reports; this does not prove old failures' physical cause.
