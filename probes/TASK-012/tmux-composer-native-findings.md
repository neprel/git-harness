# One rendered composer observation: qualified failed capsule

Executed ONCE after source f0297c9, original reviewer5703b73 and manager's exact
conditional scope. Selected image456eb1, pinned Linux ARM Claude2.1.295 SHA
cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b.
Original frozen source and all failures/reviews remain in Git. No retry occurred.

## Overall result

**Capsule FAILED**, driver exit1, final AssertionError. The controller separately
reported observed/normal native exit0, forced_cleanup false, known_remaining[].
Do not relabel the capsule as passing. Final source assertion compares
`report['provider_rejections'] == 0`; the recorded value is the empty LIST `[]`.
That comparison is false. `provider.assert_clean()` had already passed. The
parent-contract fake covered the earlier onboarding schema check but omitted
this later final zero-request assertion. This is a fixture defect, not a native
failure or missing raw data. No source fix/re-execution is part of this result.

## Direct observations

All six named rendered snapshots exist with matching native SID/cwd/PID33/birth
33338982 and status idle. Named screen row/cursor coordinates are zero-based:

| Snapshot | Rendered input | Cursor x,y |
|---|---|---|
| empty | `❯` + NBSP | 2,37 |
| typed-ascii | `❯` + NBSP + `TASK012_UNSENT` |16,37|
| after-clear-ascii | empty input; Ctrl-C-again exit hint |2,37|
| pasted-unicode-multiline | first row36 `TASK012_UNSENT_世界`, row37 `  second line` |13,37|
| after-clear-multiline | empty input; Ctrl-C-again exit hint |2,37|
| native-exit-before-submit | exact row37 `❯` + NBSP + `/exit`; autocomplete above |7,37|

ASCII and multiline probe text never received Enter. Ctrl-C cleared both in this
one finite case. Native /exit received a separate Enter only after fixed-probe
absence and exact rendered composer check. Normal native exit0 is recorded in
tmux's dead-pane status. Native hooks record startup and prompt_input_exit only;
no clear/resume or model turn was requested.

Every recorded valid provider HTTP method/path list is empty (`all_http: []`),
provider_requests0, provider_rejections[], rejecting proxy requests[]. Positive
child syscall control and IPv4/IPv6/DNS denial pass; actual native trace passed
existing loopback-only audit. This proves no observed HTTP/model admission in
this case, not authenticated Channels or terminal delivery acceptance.

**The requested tmux bracket_paste_flag is the empty string in every snapshot.**
Do not normalize it to1 or infer enabled bracketed paste from the successful
unsent multiline display. Existing shared TmuxTransport._pane requires this
field to equal1, so these observations do not meet that transport gate. Determine
whether the observed tmux version/field contract is supported before changing
code or planning another run. The controller's `paste-buffer -p` command records
what was requested; the empty mode field does not prove delimiters were used.
No approval-state, foreground ownership race or safe delivery claim is made.

## Evidence and cleanup

Raw bundle: `native-tmux-composer295/`. `report.json` retains failure and nested
controller facts; `tui-controller.json` and `tmux-screens.jsonl` retain complete
states/actions/metadata. `print.trace` retains actual syscall audit; recorder
`native-hooks.jsonl` retains normal callbacks. Driver stdout/stderr/commands and
report all copied. `native-tmux-composer295-raw-sha256.json` binds all12 raw files.

Private known nativePID33/serverPID32 births are captured; native exit0, no forced
cleanup, known remaining[] after private server cleanup. Actual evidence copy0,
container rm0 (commands.json), proxy thread stopped. No container remains for
this attempt. Root LICENSE/owner AGENTS and product files unchanged; task open.
Return this qualified result to original reviewer and manager. No automatic
retry, extra native scenario, common field change or capability advertisement.
