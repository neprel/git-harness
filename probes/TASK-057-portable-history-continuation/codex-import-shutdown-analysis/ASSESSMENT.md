# TASK057 final Codex import shutdown: read-only finding and evidence limit

Developer/1,2026-12-17. Sourcefa21/all440 unchanged. No runtime/fixture edit, Native attempt, helper replay, acquisition, signals, CI or owner-state access. This follows the actual five-phase/Git success and final startup failure; original158-file raw packet is immutable.

## Exact local source and ordering

Codex storage.write resolves the receiving effective provider/version through import_config.provider BEFORE creating the new native rollout/sidecar. provider starts one scoped owned app-server with Unix listener, validates its executable/process/endpoint/native home, initializes a peer-verified API client, queries config/read and closes that client. Its finally calls the existing launch._stop with remaining ORIGINAL deadline, then removes only the exact endpoint when the child is reaped. It returns selected provider/version only after cleanup and a final budget check.

The actual visible message is raised ONLY at import_config.py91 when `not clean or child.returncode != 0`. That proves this combined postcondition failed. It does NOT distinguish forced/unreaped stop from a reaped nonzero exit. _stop sends TERM to its unreaped Popen child, waits80% of the remaining cleanup budget, then KILLs/waits within the same deadline if required. No captured Native child returncode, _stop boolean or cleanup duration is attached to this exception.

This branch is separate from unverified startup/configuration (line56) and endpoint cleanup exception (line94). However a finally shutdown failure can mask an earlier initialization/config exception; the fact that the final message is line91 does not alone prove config/read succeeded. The actual cycle captured only Core exit6 and that message, followed by the controller's correct premature-exit assertion. No sixth MAIN occurred; the completed canonical ten-event prefix and Git handoff remain separate verified facts.

## Existing artifacts cannot choose a safe functional fix

The scoped app-server's stdin/stdout/stderr are DEVNULL. The saved cycle/Core diagnostics has18580bytes but no scoped-helper shutdown receipt or returncode. The controller has the fatal Core frame, provider counts and prior successful phase artifacts; no scoped-child PID/birth/returncode/endpoint receipt survives in these observations. The temporary Native workspace ended through existing test teardown and the owned container was already removed/absence verified. Do not reconstruct missing authority or claim that a removed endpoint implies a graceful exit.

Therefore the smallest DEMONSTRATED defect is inadequate discrimination in an existing fatal error. The native root cause remains UNKNOWN. It is not safe to ignore a nonzero code, accept a forced stop, reuse a pending import, extend deadlines, replace effective native configuration with a TOML guess, or retry the write based on these facts. Those would bypass approved protections without evidence.

## Official Native contract research, not diagnosis

The [official App Server guide](https://learn.chatgpt.com/docs/app-server) documents Unix/WebSocket initialization and version-specific schemas; it does not establish that this failed helper exited cleanly. The [versioned0.178.0 implementation](https://raw.githubusercontent.com/openai/codex/rust-v0.178.0/codex-rs/app-server/src/lib.rs) has Unix signal-driven drain and distinguishes graceful/forced shutdown. Listener startup and the processor's signal future are separate stages. The [versioned Unix transport](https://raw.githubusercontent.com/openai/codex/rust-v0.178.0/codex-rs/app-server-transport/src/transport/unix_socket.rs) preserves a guarded socket path. These support keeping the strict process/endpoint checks, not accepting missing proof.

[Upstream issue48375](https://github.com/openai/codex/issues/48375) reports an early SIGTERM/socket-publication race for0.157.1. It is a hypothesis to distinguish, NOT proof of our0.178.0 outcome, whose initialization/config outcome was not separately retained. No Native execution was used for this research. The release-tag source was accessible; a separate GitHub ref API lookup was inaccessible, so no unverified commit SHA is claimed. No upstream code was copied or modified. openai-docs guidance was read for official documentation routing.

The accompanying proposal makes only existing failure facts observable and keeps every refusal unchanged. A functional fix can be proposed only after those facts or an independently supported Native contract establish which shutdown path failed.
