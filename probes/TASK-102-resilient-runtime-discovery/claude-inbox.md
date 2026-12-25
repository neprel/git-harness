# Claude Inbox Socket: simpler transport, unproven external acknowledgement

Developer/1, 2026-12-25. TASK-102 read-only contribution; no socket connection/write, Native/model operation, profile/history/runtime mutation, or product edit. Recommendation: prefer the Native inbox over the managed Channels bridge, but do not label a successful local write as confirmed receipt. A bounded external-wire qualification is still needed before implementation promises.

## Official interface established

[Cross-session documentation](https://code.claude.com/docs/en/cross-session-messaging), inspected 2026-12-25:

- Linux/macOS basic support starts at2.1.224; all providers/feature-fetching-off need2.1.248. Native Windows needs2.1.234 and uses a named pipe.
- Interactive and `-p` sessions bind; `--bare` does not. Same-machine delivery stays local. `/status` exposes `Peer address`; its existence is not delivery evidence.
- `crossSessionInbound` accepts, holds, or drops. Permission-class defaults can hold an external sender. Explicit refusal can leave a listening socket. Held approval/expiry stays Native-owned.
- Auth-first-line is optional on Unix, mandatory on Windows. Own-child treatment requires Native-verifiable process evidence or the exported token under documented platform conditions; same UID alone is not that exception.
- Idle receivers start turns; busy receivers consume between tool calls. Peer text cannot approve permissions or execute slash commands.
- Connections need a complete line within30seconds. Size, burst, duplicate, queue and loop controls apply; an open connection is not acceptance.

These availability facts support leaving telemetry/feature-fetching settings alone. They do not establish the external sender envelope, sender identity, acknowledgement or idempotency contract.

[Environment reference](https://code.claude.com/docs/en/env-vars#variables): `CLAUDE_CODE_MESSAGING_SOCKET` is Native-produced (from2.1.224), exported to hooks/commands before `SessionStart` when bound. `CLAUDE_CODE_MESSAGING_TOKEN` follows (from2.1.228). Each session exports its own values, not inherited parent values; settings `env` cannot set them. The same page's feature-fetching section explicitly distinguishes working local messaging from unavailable Channels when fetching is off. Do not set `UDS_INBOX`, forge an address/token, clear telemetry settings, or enable Remote Control merely for this local path.

## Wire evidence and precise missing boundary

[Open vendor-repository documentation issue103048](https://github.com/anthropics/claude-code/issues/103048) is evidence of a gap, not a vendor-stable protocol specification. Independent commenters report a newline-delimited JSON object shaped as `type=user`, with nested `message.role=user` and text in `message.content`, on older macOS/Linux releases. They report no response bytes and indistinguishable delivered/held/dropped outcomes, plus questions about non-Claude sender identity and duplicate handling. Maintainer duplicate marking does not certify those observations as the current contract. No sender-name, receipt, request-ID or idempotency field should be invented.

The official page documents the optional first auth object (`type=auth`, `token`) and a line deadline, but not the subsequent external message object or response schema. Native `SendMessage` tool results are a different interface; they cannot be assumed to appear on the external socket.

Bounded read-only inspection of the locally selected compiled2.1.358 executable found relevant inbox/debug strings, not a readable producer/consumer implementation sufficient to verify framing, response or sender-policy semantics. Binary fingerprint SHA256 `82c0947e258f28cc8531d6d37fb367f06f2731c9bc06368a54038250c34b8d89`; no binary/profile copy or execution. File/version naming is provenance, not independent vendor-signature verification. Stop source hunting here rather than infer control flow from string adjacency.

Missing evidence: exact current-version input framing/limits; EOF/response behavior; whether an unrelated Git Harness CLI is a supported sender and how Native classifies it; any causal acceptance/hold/refusal signal; endpoint behavior across clear/resume; persisted peer-message/history representation. No synthetic mock can establish these Native facts. No live verification was attempted.

## Comparison with the current product

Current source1.0.9/qualified5d:

| Existing boundary | Inbox migration implication |
| --- | --- |
| `claude/supervisor.py` adds the development-Channels argument; `channel_binding.py` requires that selection. | Native inbox should need neither development opt-in nor a Channel MCP child. Preserve ordinary Native consent/policy. |
| `channel_wire.py` emits MCP channel notifications; `channel_server.py` exposes private HTTP ingress. | A direct adapter-owned Unix-socket write can remove that bridge, not replace it with another broker/daemon. |
| `channel.send` reports `UNCERTAIN` after possible notification; HTTP200 is not Native admission. | Keep that honest distinction until an inbox acceptance signal is actually established. |
| `managed.py` expects a Channel URL and otherwise returns unsupported. | Discover the current Native inbox instead; do not reinterpret the old URL as a socket or try both transports. |
| Current history handles literal Channel envelopes and a bounded Channel continuation rule. | Inbox persistence is a separate Native format observation; do not strip envelopes, reuse a Channel-name heuristic, or promote a tail to fabricate latest history. |

## Minimum coherent adapter proposal (not implementation authority)

1. Capture the address from the actual selected Native session's exported hook environment. Reuse the existing hook/registration and endpoint map; no additional registry, listener or helper process. For a later CLI invocation, refresh from the same live Native SID/cwd/profile/PID-birth association. Metadata `messagingSocketPath` is reported upstream, not yet a documented stable discovery format. Do not select by a guessed filesystem path, display name alone, or stale proof from a previous boot.
2. Keep parsing, discovery, socket I/O and native failure reasons in `harnesses/claude/`. Common delivery retains typed outcomes and the existing no-fallback/no-retry-after-possible-write rule. No screen/composer/terminal injection. Other four adapters remain untouched. Preserve literal multiline/Unicode input and existing `--from` wrapping.
3. An unrelated CLI must not borrow a target's token to pretend it is a Native child or override `crossSessionInbound`. On Unix the documented auth line is optional; actual external-sender policy still needs qualification. Never clone Native permission precedence in Core or automatically change `accept`/`hold`/`refuse`.
4. Remove only owned obsolete Channels launch/config/resource entries through existing configuration/migration mechanisms, with a clear notice and user-byte preservation. Keep the separate general MCP tools integration. Fresh managed launch, saved resume and configured user-launched attachment need one consistent current-inbox discovery path; old Channel bindings are not send authority.
5. Native inbox can queue during activity, but changing the CLI's busy behavior or timer/watcher idle policy is an explicit affected contract choice, not an accidental benefit of replacing transport. Endpoint presence also does not establish idle or absence of a permission dialog.

## Truthful short output and contract effects

- Confirmed Native acceptance, if the qualified protocol supplies it: `Message sent.` No model-completion claim.
- Definite pre-write missing session/endpoint: `Cannot send: Claude messaging is unavailable.` Keep the safe specific cause in verbose diagnostics.
- Any possible write without a causal acceptance signal: retain the existing uncertain outcome/exit mapping; `Delivery not confirmed. Check the conversation before retrying.` Do not print success, guess held/refused, retry or switch transport.
- `Message waiting for approval.` is appropriate only if an actual Native outcome identifies that state, not from a socket path or settings guess.

If owner wants `Message sent.` to mean merely complete socket submission despite possible Native refusal, that is a material success-semantics decision to record explicitly. It is not supported by the present acceptance evidence.

Affected approved contracts: FEATURE-003 R2 currently mandates **Channels** and defined delivery outcomes; it needs an approved inbox replacement while retaining built-in native-only behavior. FEATURE-001 common human/verbose/machine-result rules need the chosen truthful boundary. FEATURE-002 endpoint/discovery/config compatibility, FEATURE-005 portable peer-history/cursors/losses and FEATURE-008 run/resume/configuration need corresponding finite updates. Runtime-directory simplification and periodic catch-up are the separate reviewer contribution; do not preserve an obsolete private launch veto or add a new proof ledger just to support inbox discovery.

## Proposed ONE isolated native-consumer observation

This procedure is a proposal, not executed or authorized by this discovery assignment. It reuses the existing2.1.358 ordinary fixture's Native-owned preparation, `View`/consent/quit, gateway/health mock, `offline_provider`, `run_audited_client`, confinement and private retention. No product implementation or new general fixture framework.

Available source prerequisites: qualified1.0.9 fixture/helper source, fixed model/wire/title schema, existing Native manifest and package provenance, and a locally readable compiled2.1.358 executable. Exact old approved image tag is `task100-native:076b9fe6`; read-only inspection could not reach the Docker daemon. **Image availability is UNKNOWN, not a missing-image finding.** No daemon/container was started. The proposed Linux route must stop before Native unless its existing approved daemon/image/binary/installed-source parity can be verified. Do not substitute an unconfined host run or install anything. Manager environment/method disposition is required.

1. Fresh disposable workspace/custom profile and exact canonical cwd under the existing container/manifest. Retain `DISABLE_TELEMETRY`/flag-fetching-off setup and fixed mock gateway/model. No owner profile, Channels flag, `.mcp.json`, Channel server, Core registration, real token or external API access.
2. Reuse `prepare_native_project` unchanged in its qualified custom-profile mode: zero model/user turns, Native-written project decision, metadata idle, normal exit0, positive end, no descriptor. This is one zero-turn preparation foreground. Do not manually seed/copy a trust decision.
3. Merge a case-local `SessionStart` observation command into the existing private user `settings.json`, preserving gateway/settings and Native decision bytes. The [official hook reference](https://code.claude.com/docs/en/hooks#sessionstart) supplies stdin `session_id`/`cwd`; the environment reference supplies the Native socket. The command records ONLY those three strings in a private0600 file and emits no stdout/context. Do not capture the token or complete environment/hook input. Hook-shell parent PID is not assumed to be the Native PID.
4. Start ONE fresh **plain Native consumer**, same profile/cwd, via existing `View` with the ordinary SID option; no Channels/development switch. Existing onboarding/metadata must prove actual executable, UID, PID-birth, cwd/profile, exact newSID distinct from preparation, and idle. Bind the private hook capture to that SID/cwd. Require an actual canonical owned socket, unchanged capture and current Native association; if optional selected metadata advertises a conflicting address, stop. No guessed directory scan. This is the second and final Native foreground, the only consumer observation.
5. The research controller opens the socket as the same user but **outside** the Native child's descendant tree. Record this distinction; do not assert own-child treatment. Send no auth/token. Prepare exactly one issue-reported UTF-8 JSON line with `type=user`, `message.role=user`, and content `TASK102_INBOX_SOCKET_PROBE`. One connection/one candidate, no handshake guesses/retry/fallback/permission changes. Existing I/O deadline applies; consume the attempt before a possibly partial write.
6. Retain any bounded raw socket response, EOF versus timeout, and bytes-written facts privately **before** response interpretation/cleanup. Empty response is not an ack. The provider similarly captures the request privately before classification. Reuse the existing fixed-model single-USER, all-text, complete ordered known context envelopes/full8-or-[6,7] inventory with exact probe payload; at most one existing strictly validated optional title plus exactly one main request (quota2). Title-only is not consumption. Unknown request/response shape stops; never strip arbitrary context or accept a substring to get a reply.
7. If that main request is admitted, return only the fixed synthetic reply, require its actual Native observation/persisted pair, then use the existing owned quit and require normal exit0/positive end. Preserve output/selected metadata/private request+response before cleanup; no profile/database dump. If held/refused/unknown/modal, retain the bounded evidence and stop; forced teardown remains teardown, never a normal-exit claim. No blind consent keys or second candidate.
8. Report separately: connection/write, Native inbound outcome if actually observable, provider consumption, persistence and normal exit. A successful case is version/profile/policy scoped; it does not invent a general ack or idempotency contract. It does not qualify current product delivery or bothOS. No third-party production sender token is borrowed.

## Executed in-memory controls (not Native proof)

The following small control was run from this Markdown only. It checks literal newline/Unicode framing, capture-field minimization/SID-cwd isolation and one-shot behavior after partial-write uncertainty. It does not establish that Native accepts this candidate protocol, that an address is a live socket, or that a write was delivered.

```python
import json

PROBE = "TASK102_INBOX_SOCKET_PROBE"

def frame(text):
    if not isinstance(text, str) or not text:
        raise ValueError("invalid synthetic payload")
    return (json.dumps({"type": "user", "message": {
        "role": "user", "content": text}}, ensure_ascii=False,
        separators=(",", ":")) + "\n").encode("utf-8")

def select_capture(record, sid, cwd):
    if set(record) != {"session_id", "cwd", "socket"}:
        raise ValueError("unexpected capture fields")
    if record["session_id"] != sid or record["cwd"] != cwd:
        raise ValueError("wrong selected session")
    address = record["socket"]
    if not isinstance(address, str) or not address.startswith("/") or "\0" in address:
        raise ValueError("invalid synthetic address")
    return address

class OneCandidate:
    def __init__(self):
        self.used = False
    def submit(self, writer, raw):
        if self.used or raw != frame(PROBE):
            raise ValueError("not the one selected candidate")
        self.used = True
        writer(raw)  # Success here is only a write, never Native acceptance.

def refuses(operation):
    try:
        operation()
    except (ValueError, OSError):
        return
    raise AssertionError("expected refusal")

for text in (PROBE, "Unicode 世界🙂\nline2\r\n/compact; literal"):
    raw = frame(text)
    assert raw.count(b"\n") == 1
    assert json.loads(raw)["message"]["content"] == text
refuses(lambda: frame(""))
capture = {"session_id": "synthetic-sid", "cwd": "/synthetic/work",
           "socket": "/synthetic/native.sock"}
assert select_capture(capture, "synthetic-sid", "/synthetic/work") == capture["socket"]
refuses(lambda: select_capture(capture, "other", "/synthetic/work"))
refuses(lambda: select_capture(capture, "synthetic-sid", "/other"))
refuses(lambda: select_capture({**capture, "token": "do-not-capture"},
                              "synthetic-sid", "/synthetic/work"))
calls = []
def partial(raw):
    calls.append(raw[:3])
    raise OSError("synthetic partial write")
once = OneCandidate()
refuses(lambda: once.submit(partial, frame(PROBE)))
refuses(lambda: once.submit(partial, frame(PROBE)))
assert len(calls) == 1 and once.used
other = OneCandidate()
refuses(lambda: other.submit(calls.append, frame("foreign")))
assert not other.used
```

Future owning adapter checks should additionally cover missing/stale/wrong endpoints, real connect-before-write failure, empty/malformed replies and no fallback. Those are proposed implementation verification, not completed discovery evidence. Native clear/resume endpoint/history behavior remains a later bounded observation, not an extra launch hidden in this one-case proposal.

Mind: recalled selected native-oracle/default-MCP/private-evidence notes with semtools; they require actual consumer/outcome proof and finite scope. No inbox protocol contract was found in those selected notes. This contribution captures the useful availability distinction and remaining wire/ack boundary; no owner data or inferred receipt is retained.
