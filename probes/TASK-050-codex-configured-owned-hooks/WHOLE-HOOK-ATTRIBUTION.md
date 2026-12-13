# TASK050 whole Native hook outcome: source/retained-fact findings

Developer/1. Current44025f05/sourcee71 remains frozen. No source/test/Native/API operation, subscriber, wrapper or observer process was added. Read only public documentation/source and the stopped, controlled synthetic Codex container's retained exports. No owner profile, TTY, auth or history was read.

## Available protocol and persistence

[Official app-server turn events](https://learn.chatgpt.com/docs/app-server#turn-events) document synchronous hook/started and hook/completed notifications containing threadId, optional turnId and run. They are live notifications, not a documented hook-history RPC. Existing local `Client._request` skips notifications; `Client.thread` requests includeTurns=false. The documentation says thread/read does not subscribe.

Current published [HookRunSummary schema](https://raw.githubusercontent.com/openai/codex/main/codex-rs/app-server-protocol/schema/typescript/v2/HookRunSummary.ts) includes eventName, status, displayOrder, source identity and output entries, but no separate numeric exitCode. [HookOutputEntry](https://raw.githubusercontent.com/openai/codex/main/codex-rs/app-server-protocol/schema/typescript/v2/HookOutputEntry.ts) has kind/text. [HooksListEntry](https://raw.githubusercontent.com/openai/codex/main/codex-rs/app-server-protocol/schema/typescript/v2/HooksListEntry.ts) and [HookMetadata](https://raw.githubusercontent.com/openai/codex/main/codex-rs/app-server-protocol/schema/typescript/v2/HookMetadata.ts) describe configuration/known command order, not completed outcomes. Published Thread/Turn/ThreadItem schemas contain no completed-hook summary field/item.

Current upstream [rollout policy](https://raw.githubusercontent.com/openai/codex/main/codex-rs/rollout/src/policy.rs), lines220-231, explicitly excludes HookStarted and HookCompleted from durable EventMsg records. [HookCell](https://raw.githubusercontent.com/openai/codex/main/codex-rs/tui/src/history_cell/hook_cell.rs), lines83-117 and254-325, keeps completed failure output in TUI history; that alone does not establish JSONL persistence. Its completed output uses a generic status header plus entries, without eventName/displayOrder/command identity. Thus TUI persistence and durable protocol history must not be conflated.

These are current public main schemas/source, not a verified source-tag match for the tested0.177.4 binary. Exact-tag URLs were not accessible through the browser tool; do not claim a version-specific exhaustive API proof from main alone.

## Actual retained controlled evidence

`whole-hook-retained-rollout-facts.json` records a read-only projection from stopped `gh-task050-codex-ui-fixed`, the previously qualified actual0.177.4 Linux pass. Four exported Native rollouts have no hook_started/hook_completed summaries. Only event type counts and closed hook fields were exported, without paths, bodies, commands or transcript text. This confirms no usable retained hook summary in those four actual files; a passing quiet-hook sample alone does not prove how a failed Mac run persisted.

The current Mac failure packet exports only closed marker/seen/main-code facts. It contains no retained private controller/TTY/rollout payload from that hosted runner. The existing local controller does save a private terminal buffer in finally, but that private buffer was not part of the hosted public report artifact. The passed local fixture cannot identify the failed Mac command.

A retained synthetic log SQLite file also exists. An in-memory read of that exported snapshot returned OperationalError before any query; no log-body/absence conclusion was drawn and no raw DB/auth copy was written to the host. Original container files were not changed. Exporter already warns that live SQLite copies are not atomic snapshots.

## Smallest existing-test proposal and limit

Available **closed fallback**, if manager authorizes it after terminal freeze release: extend only existing `tests/native/codex/controller.py` marker-failure capture and existing `tests/unit/test_codex_progress.py` controls. Privately parse the already captured controlled Native system-error region, then export the exact bounded numeric native exit code when present and a finite recognized reason category, preserving unknown/unmatched explicitly. Use existing failure_observation/record_failure; keep every marker and Start/End0 assertion unchanged. No new event consumer, model request, hook command/wrapper, process, artifact path or product/API change.

However, **this fallback alone cannot meet complete event/known-handler attribution** when the Native output is the generic header plus exit text. Do not label that row SessionStart/End, managed or /bin/true from the sticky main0 values, timing, configuration order or the generic marker. It would improve the numeric fact, not establish the complete cause. I do not propose implementing it as if it fulfilled the full requested attribution.

To obtain event and handler together, an authoritative live run object with its identity must actually be available, or an existing private Native diagnostic record must carry that identity. Such a record is not present in the retained Mac packet and is not exposed by the reviewed history schema/policy. Capturing a new live notification subscription is outside the current no-subscriber grant; adding thread/resume merely to subscribe could change lifecycle behavior and is not proposed. A whole-command wrapper also changes the measured execution boundary and is not proposed.

Manager decision needed: accept the explicitly partial two-file code/reason fallback as the next bounded fact, or authorize a separate concrete whole-run acquisition route before another actual Mac run. Current source-only assignment establishes this evidence/authority boundary; it does not authorize a new Native rerun or an ambiguous success Boolean. Pre-reap remains deferred until manager releases freeze. Immediate reviewer partial/terminal relay retains priority.
