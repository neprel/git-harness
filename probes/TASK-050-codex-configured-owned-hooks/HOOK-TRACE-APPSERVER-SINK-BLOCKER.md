# TASK050 critical producer/sink mismatch: do not execute current plan

SOURCE/retained-only. The frozen3152a5e8 source is unchanged, but its TUI-file collection path cannot supply the owned app-server command spans. The earlier LOCAL READINESS PASS establishes its bounded local controls, not suitability of its sink for the actual producer. Do not commit/run Native/CI on that assumption. No product or fixture edits were made during this verification.

## Concrete process and environment chain

- tests/native/codex/controller.py90,238-242 executes the ordinary installed CLI in the existing PTY with the private environment. capsule.py supplies RUST_LOG and CODEX_HOME.
- harnesses/base.py203-227 copies environment and strips only declared adapter identity keys; RUST_LOG is not an identity key. codex/registration.py93-95 copies the request environment plus selected registration. codex/launch.py114-130 supplies it as LaunchPlan.environment. Core launch.py458-465 starts the helper with dict(plan.environment). The private helper main at codex/launch.py380 passes dict(os.environ) into run().
- codex/launch.py264-274 starts the actual `codex app-server --listen unix://...` backend with env=dict(environment), but **stderr=subprocess.DEVNULL**. Its argv has no managed-daemon switch. At278-281, the remote TUI is a separate process with its own subscriber and the same environment. This is source-level propagation proof, not observed Native process environment.
- core hook_runtime runs the configured hook engine on the server side. Exact native app-server/src/bespoke_event_handling.rs1163-1181 forwards the resulting HookStarted/HookCompleted core events to remote clients. The remote TUI HookCell renders those summaries; it does not execute the backend hook command or inherit the server process subscriber.

## Exact native subscriber/sink

Native app-server/src/lib.rs183-185 and737-777 install a fmt subscriber with NEW|CLOSE, EnvFilter::from_default_env(), and codex_app_server_daemon::stderr_writer. LOG_FORMAT=json selects its existing JSON formatter; otherwise its default formatter is used. It does not instantiate the explicit log_dir TUI file layer. Thus RUST_LOG reaches the correct producer, but the current exported CODEX_HOME/hook-trace/codex-tui.log is the wrong sink.

app-server-daemon/src/backend/stderr_log.rs29-36,54-70 uses its bounded file worker only after LOGGER is initialized; otherwise it writes ordinary io::stderr(). cli/src/main.rs1368-1375 calls maintain_stderr_log only for managed_daemon plus Unix transport. The owned launcher supplies neither that flag nor another logger activation. Consequently its server spans go to the backend fd2 selected as DEVNULL, not a file under log_dir. Setting log_dir or LOG_FORMAT cannot recover discarded bytes. No current retained backend log is available; existing DB span-context behavior does not establish durable standalone CLOSE records.

## Minimum necessary correction and scope boundary

The physical missing link is backend fd2 capture at the EXISTING codex/launch.py270 Popen call. There is no source-supported configuration-only fix in the five approved fixture/support/test paths. Native managed-daemon mode is not a substitute: it changes lifecycle/ownership and argv shape rejected by the exact owned-callback guard. Do not add it or inject a wrapper/subscriber/process.

The smallest mechanical sink change would be to route that existing backend fd2 into the already-open target runtime diagnostics.log stream (sys.stderr inside run_with_diagnostics), keeping TUI fd2 inherited and keeping all processes/commands/parents/timeouts/returns unchanged. diagnostics.py45-72 already opens that target-derived regular, no-follow, append, mode0600 file; its _Stream forwards fileno via __getattr__. Existing core exports already copy these files: core/.core-a.json.runtime/diagnostics.log; core/failed-sync/.core-b.json.runtime/diagnostics.log; core/.core-c.json.runtime/diagnostics.log.

**That product change is NOT authorized now.** It changes formerly discarded backend diagnostic behavior, and tests/unit/test_codex_owned_launch.py308 explicitly asserts all backend standard streams are DEVNULL. The current grant requires runtime/oracles unchanged. Therefore it needs a deliberate expanded source/behavior grant and independent review, rather than silently changing that oracle. Native disk IO/error behavior and potential private ancestor context would need assessment; the Python stream wrapper does not observe all direct child fd write errors.

If such behavior is approved, the minimum follow-up would touch the existing launch.py site and existing owned-launch test home for backend-only sink/unchanged TUI and parents/cleanup/returns; remove the ineffective fixture log_dir; reuse the existing core diagnostic exports for the same four-field bounded projection. Native LOG_FORMAT=json is an existing way to avoid TUI/default text formatter assumptions, but its exact CLOSE schema would need source qualification and controlled tests before implementation. Do not combine snapshots or infer invocation/slot/exit0. Existing native_isolation revalidation/report path and all original functional hook/acceptance oracles stay. This is a conditional scope proposal, not permission to edit, commit or run.

No equally small fixture-only interception has been established: monkeypatching the parent test process does not survive the CLI/helper exec chain, and modifying bootstrap scripts would add instrumentation and parent-proof concerns. Do not improvise such an interception as an approved fallback.

## Disposition

Canonical4403152a5e8 remains byte-for-byte frozen, index empty, root LICENSE preserved. All newly consulted native sources were read in memory; only primary URLs/blob/SHA256 metadata are persisted. Prior upstream files remain unchanged locally and are not staged. Manager received the immediate blocker before this packet. WORK and previous hosted-blocked outcome remain; local parser controls do not resolve the producer/sink mismatch.
