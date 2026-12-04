# TASK-016 exact final CI: NOT ACCEPTED

Reviewer/1 independently verifies completed normal push CI47276396343, attempt1,
head39e6798dbbd407892260c53bac65bedf000efa7d. All13jobs completed: eight failed,
four version-only jobs and workflow lint passed. [Closed reports, exact artifact
and raw-log hashes, failed nodes and summaries](ci39e-final-independent-review.json).
TASK-016 remains with developer/1 and unaccepted. No Release dispatch by reviewer.

The once-only collector verified API head/event/main/path/attempt, all12 artifact
API digests/run/head and22 JSON members, plus all13 private0600 raw logs. Previously
sealed Linux312/Mac312/LinuxNative evidence was reused with SHA checks. Other logs
were fetched once. Private cache /tmp/task016-review-ci-47276396343; raw logs are
not committed. All six portable reports contain4725 tests and >=85% branch
coverage (85.5769–85.7039%), which does not override failed tests/skips.

- Linux3.11/12/13 each:4718PASS/1FAIL/6SKIP/18deselected. Same R1 unsupported-host
  fixture and R2 actual-Darwin applicability findings as prior29db9fc8.
- MacIntel3.11/12/13 each:4717PASS/8FAIL/0SKIP/18deselected. Identical eight failed
  nodes in all three logs. R1 is shared; the seven additional failures follow.
- Linux functional:10PASS/2FAIL, all12 selected, zero skips/errors. Claude ordinary
  and import fail; Channels and the other four clients plus shared cycle pass.
- Mac functional:11PASS/1FAIL, all12 selected, zero skips/errors. Claude import
  fails; ordinary/Channels and other four clients plus shared cycle pass.

R3 — six stale portable platform assertions. test_interfaces opencode/pi assumes
Linux-only capability publication; test_pi_public compares support only to
Linux/aarch64; test_activation expects OpenCode enrollment only on Linux; the
Antigravity history/write tests unconditionally expect WRITE_HISTORY absent.
Exact sources test_interfaces119/133, test_pi_public36, test_activation1639,
test_antigravity_history352 and test_antigravity_write115 conflict with approved
MacIntel support. The logs show actual supported capability/activation data;
test expectations must trace to the approved supported OS/architecture pairs.
Do not remove the underlying common checks or revert supported runtime behavior.

R4 — test_claude_channel_failure_capture321 compares full process.cmdline to the
configured virtualenv Python path. All Mac logs show actual argv0 is the framework
Python.app executable. The retained assertion identifies argv0 mismatch; it does
not establish equality of every remaining argument. The
assertion fails after same PID/birth/parent and initialized-response checks. This
is a demonstrated ordinary Python launcher-path mismatch at this assertion;
source must preserve required same-process/stdio/protocol checks. No conclusion
about later assertions (not reached), Native clients or broader exec behavior.

R5 — current Native gates fail and need a source-supported correction. Both OS
Claude-imported facts identify controller.py192: unexpected MCP consent options.
Mac retains a closed valid consent region with two options and an owned-startup
warning; option3 count0. Linux retains no consent region or option counts. Do not
reconstruct Linux missing rows or attribute both failures to an identical cause.
Linux ordinary fails controller.py1019 at the subsequent busy-state assertion,
after the line1017 MAIN-existence assertion passed and message reports tmux.
Last retained non-atomic observation has foreground true, probe unknown/unavailable,
safe-terminal false; it does not prove the underlying probe refusal cause or exact
native frame. This corrects reviewer957342a7, which mapped1019 to the preceding
MAIN-existence assertion. [Exact source mapping and22 byte-identical executor
reports](ci39e-source-mapping-correction.json). No retry/timeout/guard weakening is justified
by these observations. All three facts pass the exact pure closed-text projection
(idempotent retained values, <=16KiB); no fixture/producer imports or execution.

Successful Native reports are counts plus exact selected assertion source, with
pinned version/hash/platform/Node provenance. No per-success receipts are retained.
These qualified passes do not turn either failed functional job into a release
pass. Prior TASK-028 acceptance and all failed-run histories remain unchanged.
R1/R2 correction51cfa94f is separately accepted only as source/focused verification;
it is absent from this39e run. No full replacement CI/build-only artifacts yet.
