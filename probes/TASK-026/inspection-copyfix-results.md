# Actual offline inspection — failed, qualified observations

One manager-authorized execution of correction40fe20d/manifest6d268d56 and
unchanged source/base manifest3e8961f1. **Scope consumed; no retry or additional
native command.** Original setup failure remains unchanged. Preserve all files
in inspection-result-copyfix/ byte-for-byte; hashes are recorded separately in
inspection-copyfix-result-hashes.json. No product change or support claim.

## Overall outcome

Driver exit1. Source/client transfer and chmod succeeded under the same91ef
image/capabilities; actual image, no mounts and NetworkMode none were checked.
The audited capsule ran once. Its existing final audit raised
`native client attempted non-loopback connection`; capsule.json was therefore
not produced. Do not fabricate a passing capsule or relabel this result.
Export exit0, container rm exit0, and a later inspect verifies absence.

The trace records attempted DNS connections to0.250.250.200:53 with ENETUNREACH,
including unfinished/resumed calls. The audit correctly rejects attempted
outside destinations even when denied. No outside endpoint was granted/mocked.
The existing isolation and positive-child-audit gates precede native execution
in the exact frozen source; no full successful native audit is claimed here.

## Qualified native facts

- Exactly the two reviewed help commands completed with exit0, no timeout or
  forced cleanup. General help was3511stderr bytes; agentapi help268stdout bytes.
  Exported help removes token-bearing lines and final newlines; raw byte hashes
  in inspection.json correctly differ from the normalized exported file hashes.
- Actual agentapi help lists get-conversation-metadata, new-conversation and
  send-message. This establishes executable command availability only. No such
  command body was called; no existing-TUI delivery/admission is proved.
- One optional ordinary PTY startup, PID60/birth1796020332.91. Its sampled
  listeners were127.0.0.1:37451 and127.0.0.1:46363. Neither listener's role,
  protocol, CSRF authority or conversation association is established. Do not
  probe a guessed port or infer an endpoint from these numbers.
- One EOF control character was sent. Native remained running at the12s bound;
  fixture reap sent SIGTERM, and Native then exited0. `forced: true` must remain
  true: exit0 after fixture termination is not normal EOF/session cleanup proof.
- Terminal output3350bytes is represented only by length/hash. No ready, idle,
  normal-consent completion or model-provider UI state is inferred from that hash.
- No SessionStart or Stop helper record was captured. That is absence during this
  bounded no-prompt startup/termination, not a universal lifecycle conclusion.
  No conversation DB appears in the retained file metadata; a summaries DB and
  generated CLI configuration/builtin/cache/log files do. No transcript/schema/
  profile/token contents were exported. No native conversation ID is verified.

No user prompt, Enter, send/get-metadata call, remote-control action, account,
model response, Core worker or canonical history was used. The dummy Gemini
provider was configured with the documented closed loopback test endpoint.
No real credential/profile or paid inference was used. Actual model protocol,
local API context, hook timing after normal conversation initialization and
complete1.5.20 history/import remain unverified.

Return these actual qualified results to original reviewer before a new scope.
Continue bounded source investigation of normal CLI startup/background DNS and
native agentapi context; do not relax audit, guess endpoints, add privileges,
invent a control service, or claim adapter parity from help/listeners alone.
