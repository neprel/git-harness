# TASK-028 coherent Claude macOS fixture source — developer/1

Ready for original independent source review; no actual Claude macOS result.
Runtime metadata component f20245e7/69c25d9c and common Darwin foreground
component eb0de87c/890084ac remain separately source-accepted. This change adds
no product code. Codex capture validation47084941230 is pinned to7077c668 and
excludes this Claude work. Earlier Codex47069871873 remains failed/unknown.

## Approved scope and selection correction

CHANGE-011 and manager dispositions authorize minimum equivalents for the
existing ordinary, imported-context and Channels cases, with all real client,
owner/SID/receipt/history/refusal/normal cleanup criteria retained. The actual
prior acceptance map selected only ordinary and Channels; the imported test
existed but was omitted. A focused map assertion exposed the mistaken earlier
three-mapped description. Manager explicitly authorized including that existing
imported test under FEATURE-011 R7 on BOTH operating systems. Only Claude's
run_resume alias changes; ordinary still runs and verifies its cold resume.
Other client selections and the one separately dispatched shared cycle remain
unchanged. Prior results are not retroactively three-case results.

## Minimum OS fixture equivalents

- Ordinary/import gates select only Linux ARM Docker or Darwin Intel before
  client lookup. Exact Claude2.1.295 and Node22.19.0 file hashes select the
  integrity-checked Mac artifacts; Linux hashes and strict manifest fields stay
  unchanged. Mac roots resolve /tmp to the kernel's canonical path. The same
  installed public Core/configuration and original controllers execute.
- Mac capsules retain actual inherited child non-loopback denial; no strace
  data is fabricated. Channels uses the exact pinned Mac Claude and a known
  Native PID's psutil terminal plus its captured birth. Existing terminal
  separation, Native foreground and no owned-run handoff guards remain.
- Darwin privileged-port handling is an OS fixture equivalent, not a root
  Native launch. Apple XNU's [immutable bind implementation](https://github.com/apple-oss-distributions/xnu/blob/43a90889846e00bfb5cf1d255cdc0a701a1e05a4/bsd/netinet/in_pcb.c)
  excludes INADDR_ANY from the specific-address reserved-port privilege check.
  The actual ordinary-process control reproduces loopback443 EACCES and
  wildcard443 success. Outside confinement the control only binds/closes; it
  never listens. Actual wildcard TLS serving runs ONLY after child verification
  of the unchanged sandbox, whose inbound policy permits loopback only. The
  source profile and external-denial checks are unchanged; no new external
  inbound experiment or stronger observation is claimed.
- A child verifies both canonical TLS names using the generated CA before
  Claude launches. This consumes zero HTTP/provider requests. A wrong TLS name
  is refused. Only the disposable GitHub Mac preparation step adds the two
  host aliases; explicit GitHub/OS checks precede this operation. No owner's
  host/configuration, sysctl, root mock/Native, new proxy, FD handoff, dependency or
  certificate bypass is used. Linux continues binding127.0.0.1.

## Equivalent qualified Channels lifecycle evidence

Linux sender, SIGTERM result and syscall ordering proof is byte-for-byte
unchanged; its caller block moves to a function with identical AST. Mac
subscribes to ONE captured original timer PID/birth while positively alive
before/after subscription. After normal Native exit and before fixture cleanup,
Darwin NOTE_EXITSTATUS must positively report that exact process's exit0.
Missing status, a different PID/birth, an error, signal or nonzero exit fails.
There is no process census, signal, wrapper or new product observation service.

The existing automatic-history oracle still requires the actual unsynced
assistant suffix, advanced native cursor, original descriptor and stopped
original worker BEFORE manual sync; later sync must remain a no-op. Both
forced-worker and forced-Native cleanup prohibit success. Mac's explicit report
mode records these functional facts. Signal sender and kernel exit order remain
"not observed"/"not inferred"; legacy Linux sender/order booleans are absent.

The existing source execution route is direct Native exec in View, not
git-harness run or an owned supervisor fallback. Generated SessionEnd executes
the installed-origin/digest-guarded hooks.main; hooks.handle pairs the verified
Native parent with its original direct receipt before finalization. MCP EOF
only closes ingress, with no finalization call. The controller does not add a
manual cleanup/sync before taking its automatic-End history evidence. Existing
wrong-parent, original-receipt, failed-sync and stale callback controls remain
in the default suite. Read-only managed-hook sampling is unchanged. These are
source/control facts, not proof that a hosted Native Mac hook has executed.

## Finite timing and workflow

Manager selected the [source ledger](claude-macos-timing-proposal.md) before
policy edits: ordinary530/548, import380/398, Channels294/314, outer1375;
provider holds63/20/97 overlap those same operations. Ordinary/import positive
operation15/wrapper20/startup45/wait20/close30; negative CLI5/8, changed-SID
probe5, timer-death0.8 and all product/helper/protocol/hook/negative bounds stay
unchanged. Channels CLI15/18, startup45 and individual phase windows stay fixed.
The file-only import seed uses three codec allowances15 within reserve45;
its writer/checkpoint work shares the existing local residual. Python-I test
support bootstraps after product imports, with real isolated-process checks.

Only the direct candidate Mac job changes Codex to Claude, retaining the free
Intel runner, current wheel and30-minute bound. The reused Linux serial job's
sole change is watchdog20 to90. The reused Docker job invokes --inside, so
its operative capsule allowances are Codex1097 + Claude1260 + OpenCode400 +
Pi628 + Antigravity748 + shared cycle420 =4553s (76min rounded up), leaving847s
for provision/report work. The earlier4450 outer-based example did not describe
this --inside job and is corrected here. These are finite watchdogs, not expected
runtime or new latency requirements. CI/release/dispatch schemas are unchanged.

## Verification and reproduction

From works/:

```sh
uv run --locked pytest -q
uv run --locked pytest --no-cov -q tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_claude_native_gate.py tests/unit/test_claude_channel_native_proof.py tests/unit/test_claude_channel_native_suite.py tests/unit/test_ci_release.py
uv run --locked python scripts/lint_workflows.py
uv run --locked python scripts/check_native_acceptance.py
uv run --locked python ../probes/TASK-028/check_claude_macos_source.py
uv run --locked python ../probes/TASK-028/check_darwin_tls_bind.py
uv build
uv run --locked python ../probes/TASK-028/check_codex_macos_distribution.py
```

Final4104 PASS/18 Native deselected/61warnings/90.67% coverage with branch
measurement/119.00s. Focused327 PASS16.84s; Ruff/format20 files PASS;
workflow/requirement-map checks PASS. Current source/wheel/sdist111 Python/TS
files match exactly; clean distribution29 checks PASS. The ordinary TLS proof
is byte-identical across two executions, with child IPv4/IPv6/DNS denied,
canonical-name TLS connected, wrong name refused, HTTP0 and server joined.
Known-process Darwin exit tests use ordinary Python only, including nonzero
refusal. No Native harness, paid inference, dispatch, push or publish occurred.

[Preservation controls](claude-macos-source-controls.json),
[TLS scalar proof](darwin-tls-bind-observation.json),
[upstream metadata only](darwin-tls-bind-source-facts.json).
Initial focused passes included298 then322; subsequent actual selection checks
exposed the two-node omission and then one stale two-node expectation. The
initial full run had4103 PASS/1 stale cardinality failure; both expectations
were corrected after manager's explicit map disposition. Final results above
supersede those checks, without a Native conclusion. TASK-028 remains WORK;
Claude/Codex actual and shared cycle remain subject to independent acceptance;
TASK-016 remains held. Owner LICENSE and unrelated working files are preserved.
