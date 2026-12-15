# TASK-050: Failed hook producer trace (source-only)

The retained current Mac failure is unexplained. The inspected exact rust-v0.177.4 source does not establish a concrete producer of Failed plus an empty Error for these local SessionStart/SessionEnd commands. This is a bounded source trace, not proof that the actual runtime emitted an empty Error. No implementation, Native execution or CI rerun was performed.

## Rendering versus production

`hook-cell-rust-v0.177.4.rs` output_lines/push_full_hook_output_entry render a completed Failed summary as `Hook failed`; an empty Error entry can render a bare branch because split('\n') still yields one component. Failed with no entries renders no branch. Leading-newline text is another renderable shape. The retained public projection is insufficient to choose among full runtime summary, terminal rendering or capture loss.

`tui-src-chatwidget-protocol.rs` forwards HookStarted/HookCompleted summaries to hook_lifecycle unchanged. `tui-src-chatwidget-hook_lifecycle.rs` copies completion summaries and inserts persistent completion cells into history. Visibility timers do not create Failed or Error. `tui-src-chatwidget-turn_runtime.rs` clears active hook cells on start/completion/finalization. Its cancellation comment explicitly drops unmatched transient rows; it does not turn an unfinished hook into Failed+empty Error. Previously completed failure output can remain in history. Thus history can explain persistence, but neither transience nor current-command attribution is established by this transcript.

The /hooks browser is a configuration list: `tui-src-chatwidget-hooks.rs`, `tui-src-bottom_pane-hooks_browser_view.rs` and its render module display handler configuration/status_message and toggles. This is distinct from runtime HookCell completion events. The current capture label is not an authenticated runtime event.

## Concrete local engine paths

`code127-upstream-dispatcher.rs` constructs Running with empty entries, and completed_summary copies supplied status/entries. `code127-upstream-events-session_start.rs` creates Failed from Some(error), nonzero exit, missing status or invalid JSON. The latter three have explicit nonempty messages. `code127-upstream-events-session_end.rs` similarly uses supplied error, nonempty trimmed stderr or a fixed nonempty status message. Neither parser generates an empty Error from a normal zero exit.

`code127-upstream-command_runner.rs` passes errors from trust, executor, spawn and wait through their string representation; stdin-write errors have a fixed prefix; timeout explicitly emits `hook timed out after Ns`. BrokenPipe is ignored in this exact version. The inspected local PTY implementations contain explicit nonempty internal errors and OS IO errors; no concrete empty error producer was found. An arbitrary error.to_string() path is not proof of a nonempty string in every uninspected dependency.

Async shutdown aborts/drains tasks; core hook_runtime emits returned summaries unchanged. Inspected TUI termination drops unmatched live rows. No inspected cancellation path synthesizes Failed+empty Error. This does not exhaust every outer runtime/task cancellation path and cannot establish actual Mac chronology. A timeout with its reason lost in capture remains distinguishable from a timeout that produced no reason; the latter is not supported by this runner source.

## Receipt scope and a cause-oriented next step

The four configured entries are preserved user /bin/true plus managed callback for each event. Existing executed-hooks.json records managed main() return only, keyed by event with sticky nonzero behavior. It cannot identify invocation, preserved user command, shell/spawn/exec failure, observer failure or whole-command exit. Both main receipts of zero therefore cannot certify all hooks succeeded.

Existing native `codex.hooks.command` trace spans already record event_name, source, display_order, timeout_sec and command_outcome (completed/trust_error/spawn_error/wait_error/stdin_error/timeout paths). If retained native trace evidence is available, inspect only those closed fields and compare display_order with the exact retained configuration. This can discriminate the command slot and runner failure class without changing commands, parent process, exits or oracles. It does not expose exit_code/error text in this span and cannot by itself prove whole-command status. No matching current-run trace evidence has been established in the public packet. Enabling/retaining such existing tracing would require a separate authorized plan after verifying the native logging/export path; no rerun is proposed now.

There is no source-supported complete exact-command attribution using the current event-key main-only receipt alone. Do not wrap the managed exec in a child/wait wrapper: that changes the verified parent relationship. Do not add a subscriber, process or service. First determine whether current retained native logs contain the existing command spans; otherwise report the evidence gap rather than change another CSI rule.

## Source provenance and integrity

Sources are immutable raw files from https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/ . The retained recursive tag tree is from https://api.github.com/repos/openai/codex/git/trees/rust-v0.177.4?recursive=1 and is not truncated. Filenames preserve original path components with hyphens; the original command runner/dispatcher/event/engine files were retained by the prior CODE127 source probe. SHA256 hashes accompany this report. This source research does not change the current hosted verdict: CI49183750401 HOSTED BLOCKED, Mac Codex first finish failed, reason/handler/chronology unknown; Mac Agy and cycle passed. See hosted-review-49183750401/ASSESSMENT.md for independent terminal reconciliation.
