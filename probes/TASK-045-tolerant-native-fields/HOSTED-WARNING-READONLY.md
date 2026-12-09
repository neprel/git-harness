# TASK-045 read-only warning/capture inspection

Manager requested concurrent source/ordinary-fixture inspection while sole
reviewer watches CI48191838550. Product sourceec58394233ba370a2b9cd6bae8bc89636c533f3f,
436-file manifest94ab39ff verified unchanged on current HEAD3d07a0b30aaa5596bb639ce4098bec5d00a00168.
No tests/native commands/CI observation/download/cancellation/patch were performed.
Only this evidence note is new; source/tests/index remain unchanged.

Finding: no concrete blocking mechanism established from the inspected sources
or existing ordinary controls. Hosted duration alone is not a failure. No current
per-adapter/stderr/frame evidence was obtained by this worker, so this inspection
cannot identify the hosted stage or rule out a native-specific interaction.

Warning sinks and known boundaries:

- The five history helpers use synchronous print(..., file=sys.stderr), bounded
  escaped field names, no values, locks, callback calls, retry loops or extra
  subprocesses. They emit per encountered field, not deduplicated. Repeat reads
  can repeat diagnostics; this is a possible volume cost, not measured hosted
  backpressure. The code does not parse stderr as history/JSON/RPC data.
- Codex api.Client initialize/thread/queue warnings use the same stderr helper;
  RPC response data comes from its distinct Unix socket (api.py:93 onward).
  launch.py:219-236 starts backend with DEVNULL stdio and foreground TUI with
  inherited terminal stdio. Bootstrap can call owned.root -> client.thread while
  TUI is active (launch.py:114; owned.py:138). Therefore parent warnings CAN share
  the foreground terminal during bootstrap; local source does not prove an
  unread pipe or terminal corruption. The bootstrap still checks its existing
  budget. Normal run later waits for actual TUI exit, without warning polling
  (launch.py:257 onward). No warning retry was added.
- Claude history diagnostics run in whichever Core process reads history. The
  owned native child inherits terminal I/O (supervisor.py:131); original-owner
  final sync occurs during finalization. Lifecycle hook warnings target helper
  stderr and leave its normal return protocol unchanged (hooks.py:21/main).
  Native macOS foreground fixture deliberately redirects Python Core sys.stderr
  to a file, retaining native inherited fd2 (controller.py:74-86,946). Existing
  test_claude_native_gate.py checks that exact platform boundary. Channel fixture
  redirects MCP-helper fd2 to mcp-helper.stderr (channel_capsule.py:23-37); MCP
  frames use stdout through channel_wire, not this diagnostic channel.
- OpenCode registration.ts:164-167 starts helper stderr as a pipe and immediately
  starts new Response(child.stderr).text(), while reading stdout protocol
  separately. This reader runs before helper writes, so the inspected code does
  not leave stderr undrained until helper exit. API JSON is decoded from HTTP,
  not stderr. Queue identity/uncertain no-retry remains unchanged.
- Pi package-version warning is observational discovery stderr; history warnings
  occur in Core decoder, not a new extension stdout response. Antigravity status
  warnings happen in existing runtime._observe callback before exact parent/
  identity processing (runtime.py:156-182); registration delegate and completion
  paths retain existing stderr diagnostics/stdout replies. No evidence from
  existing fixtures establishes a native callback stderr-reader deadlock.

Existing runner/controller capture prevents the simple undrained-pipe theory:

- macOS run_native.py:465 calls Processes.capture: two TemporaryFiles, root wait,
  cleanup, size snapshot/pread (tests/support/workspace.py:68-110). No pipe EOF
  wait for descendant-held stderr on that path.
- Linux run_native.py:481-485 uses process.communicate(), draining stdout/stderr
  concurrently. This is not wait-before-drain.
- Claude message fixture uses TemporaryFiles and root result/pread rather than
  descendant pipe EOF (controller.py:124-159). Codex CLI uses capture_output=True
  via subprocess.run (codex/controller.py:108), which communicates internally.
- Cycle.cli captures child stdout/stderr separately (cycle_controller.py:193),
  while cycle.completed calls decoder in controller itself (481). Parent pytest
  capture is distinct from the foreground child PTY. Cycle.wait pumps/observes
  its view and repeats its existing predicate (335); a persistent mismatched
  screen/state can keep that existing wait alive, but no warning-caused mismatch
  or current hosted wait location is available here. Do not infer it from time.

Ordinary proof reused, not rerun: final5254P and independent8+17 controls include
field-name visibility, no stdout/private-value leak, preserved content/no-op/
prefix, admission/no-retry. Examples test_claude_history.py:25-47,
test_codex_api.py:344/372, test_opencode_api.py:27/434; reviewer-r2-recheck verdict
records exact-source verification. These checks establish decoder/API behavior,
not real native terminal rendering or hosted liveness. A warning can in principle
block synchronously if its destination stops accepting output, but no such sink
was demonstrated in this inspection; proposing a framework/timeout/patch would
be speculative. Wait for sole watcher's concrete native result/failure evidence.
