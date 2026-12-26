# Message delivery

`message TEXT` sends one argument unchanged. With no argument it reads all stdin,
including Unicode and trailing newlines. Empty input, NUL, and simultaneous
argument plus stdin data return exit 2. Text is data, never shell source.

`message --from SENDER --target RECIPIENT TEXT` first validates the sender
registration using the same configured path completion as the recipient.
Completion does not create a sender registration. A sender can be offline.
Delivery receives a JSON object with exactly `from` (the absolute resolved sender
file) and `message` (the original text). Native delivery and the future no-SEND shared fallback use the same serialized
envelope. The absolute `from` value can be used as a reply's `--target` from
another directory. It is routing information, not authenticated identity. No
automatic reply is generated.

The common `deliver` service accepts a canonical Target, text, harness registry,
timeout, and optional captured recipient/owner. Background callers use the same
service. It freshly resolves the selected Native association, probes it, and
rechecks descriptor/process/SID/action endpoints before the one adapter submission.
Native API calls run outside the target mutation lock under the original budget.
Unknown or unavailable current observations refuse; an idle input or explicitly
supported Native queue is required. A worker cannot adopt a newer SID on the
same process between its readiness check and delivery.

OpenCode submits one Native queued follow-up to the captured root SID through its
verified service/frontend association. The owning adapter validates its actual
API result and preserves the original text or sender envelope. Completion means
Native submission, not model processing or wakeup. An uncertain result is final:
there is no automatic resend, fallback or additional acknowledgement mechanism.
Earlier installed Native observations retain their recorded version/mode scope;
changed receiving behavior still requires the release's Native qualification.

All five built-in integrations use native delivery only. A native-capable adapter
remains native-only when its send is unavailable or unsupported. Accepted,
deferred and uncertain results are final; possible admission never permits retry
or fallback. No harness is launched, resumed or changed for delivery. Native
timeout/transport errors return uncertain.

Claude uses the exact selected session's Native Inbox Socket, without development
Channels, an MCP delivery helper or terminal fallback. It rechecks Native
SID/process/profile and the hook-published socket before one framed send. A full
supported write returns accepted0 without waiting for an acknowledgement; it does
not claim model completion. Connect failure is unavailable; partial/failed write
is uncertain5 with no retry. Native inbound policy remains in control. Readiness
observes Native metadata/socket identity without sending a message or reading the
composer. General MCP tools remain separate.

Only a future adapter without declared native SEND capability can use the
existing shared tmux transport. It does not invoke a native send first. This
fallback requires the saved pane and explicit server socket, a live native
owner, matching process ancestry, matching controlling terminal and foreground
process group, and no dead pane/copy mode/disabled input. On Linux this uses only
the known recipient PID's kernel terminal/process-group fields, bound to the actual
TTY device and stable process birth. The sender need not own that controlling
terminal. Other platforms retain conservative terminal-query behavior. The receiving harness
must be verified to accept standard bracketed-paste framing.
The adapter must separately attest `ProbeResult.safe_terminal` at a verified idle
text prompt, with no approval or unrelated partial input. It defaults to false. A safe
native queue is not proof of a safe terminal prompt. Discovery reads TMUX_PANE
and the actual server's socket path; automatic init uses it only when native
process ownership and pane association are verified. Explicit registration of
another session never acquires caller environment endpoints.

The transport rechecks native state, ownership and pane association before loading
a private named buffer, immediately before literal bracketed paste, and before
submission. Before paste, ProbeRequest.expected_input is None (empty input).
After paste, it is the exact full pasted text; safe_terminal must verify that
known text and exclude unrelated input or approval state. Probe itself never
changes or submits input. It stores explicit bracketed-paste delimiters with the
text in one buffer and preserves newlines with `paste-buffer -r`. This avoids
depending on tmux's conditional `-p` insertion or an unexported mode field. Control characters
that could terminate bracketed paste or act as terminal keys cause deferral.
A changed/approval state prevents Enter. Expected configuration/ownership errors
after possible paste return uncertain (exit 5), while configuration errors before
any paste retain their invalid-configuration result. Once paste has been attempted, failures
or a state change return uncertain; do not retry blindly. The private buffer is
removed after the attempt, including failure paths. All tmux commands use `-N` to prevent server startup. Subprocess calls use
argument arrays, stdin bytes encoded as UTF-8 text, and bounded timeouts.

Completed Native submission prints `Message sent.` without payloads. A genuinely
unknown/partial outcome prints `Message status unknown.`; definite refusals use a
short `Cannot send:` result on stderr, even with quiet.
Verbose adds safe selected target/transport/reason details; structured meanings
and machine fields remain unchanged. Exit codes are 0
accepted, 3 unavailable/deferred, 4 unsupported, and 5 uncertain. Accepted now
means successful completion of the supported Native submission operation, including
a void API call or full socket write without an extra application receipt. This
is not proof of policy acceptance, wake, processing, reply or task completion. Configured native support is
verified for the [configured modes](../README.md#five-harnesses-explicit-boundaries)
on Linux ARM64 and hosted macOS ARM64; synthetic common-transport tests alone do not
establish it. See the [CLI reference](cli.md#message) for syntax and next actions.


## Pi native follow-up

Pi submits literal user text through its installed extension's supported
`sendUserMessage` follow-up. A successful supported SDK call returns accepted0 and
`Message sent.` even when that API returns void. Earlier observations that returned
uncertain solely because no extra receipt existed retain their historical scope;
that receipt-based interpretation is superseded. Known Native rejection is not
success; partial/failed or genuinely unknown outcomes remain5 without retry or
terminal fallback. Receiving, reply and persisted-history checks are independent
of submission, and changed actual Native qualification remains TASK-108.

The current Native SDK still verifies the recipient and readiness. Unknown
readiness does not mean a busy turn or failed MCP consent. Built-in messaging
never types into a terminal or invents a model-completion acknowledgement.

Registration rediscovers a tmux pane for a verified visible native TUI instead
of carrying the previous runtime's pane through a switch. Codex managed run
checks its remote TUI separately from the headless backend. Native-only operation
remains valid when no pane can be verified. Pane metadata never enables terminal messaging for a built-in integration. The
original owner, exact input and safe-terminal checks apply only to the shared
future no-SEND fallback.
