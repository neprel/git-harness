# Pi RPC + terminal output: ordinary-process backpressure counterexample

Source-only response to actual47055827696 receive TimeoutError at protocol137.
No product or fixture edit, Native client/SDK import, actual replay, extra
report diagnostics or deadline change. Actual hosted physical cause remains
unknown; source context and owner/peer/last-known qualifiers are preserved.

## Source facts

The current native controller calls View.pump once, then synchronously calls
state()/adapter probe. It also waits synchronously inside subprocess.run for
Core CLI operations. No owned PTY bytes are read during those blocking waits.
The real extension's socket handlers, snapshot/respond and terminal rendering
run in Node's main event loop. Frame/owner/path/peer guards remain unchanged.

Pinned [Node22.19 process I/O documentation](https://raw.githubusercontent.com/nodejs/node/v22.19.0/doc/api/process.md)
states POSIX TTY stdout/stderr writes are synchronous and block the event loop
until complete. The locked Pi TUI0.80.6 archive's terminal.js uses process.stdout.
write at20 source sites. [Source URL/hash/integrity facts](pi-rpc-pty-source-facts.json)
verify the TUI archive against the existing lock SHA512 and record source hashes;
all downloaded upstream bytes remain private outside Git, never executed. This
source relation supports a candidate terminal backpressure mechanism, not proof
that exact hosted Pi output filled its PTY.

## Real callbacks + real Core protocol reproduction

From works/:

```sh
uv run --locked python ../probes/TASK-028/check_pi_rpc_pty_backpressure.py
```

Authored Node host `pi_rpc_pty_actor.mjs` extracts the actual installed extension
snapshot/respond/listen/close/same/canonicalFile source after TS erasure. It
supplies ONLY synthetic SDK context/fence data, not Pi or an actual SDK import.
Actual read/parse/frame/request-owner/origin/snapshot/response/end/cleanup code
runs unchanged. Ordinary Node26.12.1 on local DarwinARM gets its own private
Unix socket (dir0700/socket0600) and Python PTY, positive actual PID/birth owner.
Python uses the REAL protocol.exchange including actual Darwin peer API/path/
inode/liveness/request/response guards, no mocks/bypasses in that Core path.
No mutator is invoked. Each case has ONE readonly probe, no query retry.

Four controlled cases, [scalar results](pi-rpc-pty-backpressure.json):

| Case | Same actual Core exchange outcome |
| --- | --- |
| Normal output | current reply |
| 16MiB synthetic process.stdout.write to undrained PTY | TimeoutError atprotocol137 recv |
| Same synthetic output, concurrent controlled PTY reader | current reply on ONE probe |
| Wrong owner label | unknown reply, not timeout |

The blocked-output case drains only AFTER its retained failed probe so the
ordinary process can finish and exit normally. The concurrent-reader case is a
separate controlled process, not a retry of that failed request. All4 actors
exit0 and actual extension.close removes their owned socket directory; synthetic
output is counted/discarded, never persisted/exported as a transcript. Ephemeral
configuration/owner values stay private. Final process.stdout.write reproducer
matches the locked TUI output sink; an initial prototype used fs.writeSync, with
the same candidate mechanism. No paid inference, real credentials/profile or
cached Native execution. No independent agent/Codex thread is created.

This verifies a deterministic ordinary-process fixture counterexample: a valid
request can pass exact kernel peer/owner/path checks, then receive no timely
reply because the server event loop is blocked on terminal output its host does
not consume. It does not establish hosted Pi byte volume, callback chronology,
SDK responsiveness, actual IntelNode22 cause or full registration/delivery
support. Normal/wrong-owner outcomes verify actual handler framing/end/refusal
in this controlled host, not every native mode.

## Smallest proposed fixture interaction correction

Keep the existing View.pump running for open owned views while the controller
waits for the SAME synchronous probe or Core subprocess callback. A temporary
Python worker for that existing call allows the controller main thread to reuse
existing PTY pump/input-response/observation logic; join before return/cleanup,
return the exact result or rethrow the same callback exception. This is OS
fixture concurrency, not a new agent/Codex session or background service. No
additional Native query, retry, prompt/user key sequence, product callback or
clock/deadline framework. Original15/20/603/628/643/75 policy remains unchanged.

Concrete source must handle open/closed descriptor lifetime, worker completion,
pump and callback errors, no input retyping, one exact callback/subprocess call,
all-owned-view pumping, joins before cleanup and original global deadline/cleanup
semantics. Do not run a second concurrent pump on the same PTY or let worker work
survive cleanup. Source counterexample via actual corrected helper, privacy/
identity/order/error/deadline/cleanup controls and original reviewer coherent
review precede any manager-selected actual run. No correction implemented here;
manager exactscope coordination requested. TASK028WORK/016held/oldFAILs/Agy902/
OC11878/LICENSE retained.
