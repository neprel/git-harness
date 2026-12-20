# Git Harness

CLI for local coding-agent sessions: messages, watchers, timers and portable history.
Works with existing TUIs. No LLM calls by Git Harness.

## Features

| Function | Example |
|---|---|
| Transfer context through common history | Exit source → `git-harness run --harness claude` |
| Message a running agent; provide a reply target | `git-harness message --target agents/developer/1 --from agents/manager/1 "Run tests"` |
| Watch files or logs | `git-harness watcher --target agents/reviewer/1 --path "src/**/*.py" --message "Review changes" --background` |
| Send interval or cron reminders | `git-harness timer --target agents/developer/1 --every 5m --message "Check tasks" --background` |
| Check availability and state | `git-harness check --target agents/developer/1 --json` |
| Start or resume an interactive session | `git-harness run --harness codex` |
| Stop workers; collect orphaned watchers/timers | `git-harness stop` / `git-harness stop --gc` |

## Get started

Requires [uv](https://docs.astral.sh/uv/), Python 3.11+ and a supported native client.

```sh
uv tool install git-harness
git-harness run --harness codex
```

`run` ensures the chosen integration and enables common history. Grant normal
client trust; exit the source harness before switching. `config --dry-run` previews
setup, `init` registers a session and `prime` prints examples. Direct-native
launches checkpoint lazily on explicit `sync` or the next managed run.

## Supported harnesses

| Harness | `message` | Registration / status | History / resume |
|---|---|---|---|
| Codex | `thread/queue/add` RPC | Scoped `app-server` + remote TUI for `run`; ordinary shared-daemon hooks/queue separately | Rollout JSONL; `resume ID` |
| Claude Code | MCP `notifications/claude/channel` (opt-in) | Hooks, owned metadata; MCP when enabled | Session JSONL; `--resume ID` |
| OpenCode | HTTP `POST /api/session/ID/prompt`, `delivery: queue` | Plugin + session/activity API | Session export/import; `--session ID` |
| Pi | Extension: `pi.sendUserMessage(text, {deliverAs: "followUp"})` | Extension events + local socket | Session JSONL/branches; `--session FILE` |
| Antigravity | Local API `SendUserCascadeMessage` | `statusLine` + completed-turn `Stop` hook | SQLite history; `--conversation ID` |

Watchers/timers use the same delivery. Native first; tmux fallback requires
definite non-delivery and verified safe input: paste, then Enter. Uncertain
admission is not retried. Other harnesses require an adapter.

[History losses](works/docs/history.md) apply, including Antigravity replies absent
from native storage. [Tested platforms/modes](works/docs/testing.md): portable
Linux/macOS interfaces. Existing isolated native jobs use Linux ARM64 and hosted
macOS Intel; their CPU selection is not a runtime allowlist. Actual client
versions and artifacts belong in technical reports. Windows integration remains
unverified.

## Agent identity

One registration per directory. Default: `.harness/agent.json`.
Override names with `GIT_HARNESS_DIR` / `GIT_HARNESS_FILE`.
Native integration maintains it:

```json
{
  "agent_id": "curious-fox-a82f",
  "harness": "claude",
  "codex": {"session_id": "thread-A"},
  "claude": {"session_id": "session-B"}
}
```

- `agent_id`: registration label; verified runtime changes produce a new label.
- `harness`: current/last-used harness; nested objects retain native session IDs.
- Optional fields: transport endpoints and tmux pane. Availability comes from `check`.

`--target` / `--from` accept a directory or registration file. `--target` defaults
to `.`; watcher `--path` resolves from the command’s working directory. History
is stored separately in adjacent `history/` when enabled.

## Agent development

Each agent has a launch directory, e.g. `agents/developer/1`.
[Specs](specs/current/git-harness/SPEC.md) define behavior; the manager assigns
[tasks](tasks/), the developer implements, an independent reviewer accepts:
**work → review → done → close**. The manager closes accepted tasks.

Substantial changes need owner approval. Accepted changes update current specs
and enter the archive. [Probes](probes/) hold evidence; Git/task reviews preserve history.
Product source: [`works/`](works/).

## Guides

[CLI reference](works/docs/cli.md) · [Setup](works/docs/configuration.md) · [Delivery](works/docs/delivery.md) ·
[Watchers](works/docs/watchers.md) · [Timers](works/docs/timers.md) · [Publishing](works/PUBLISHING.md)

MIT licensed; see [third-party notices](works/THIRD_PARTY_NOTICES.md).
