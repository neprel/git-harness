# Git Harness

**Connect your coding agents. Keep your context when you switch tools.**

Git Harness is one CLI for working with local coding agents in their existing
terminal conversations. Use it from another terminal, a script or another agent.

## What you can do

- **Carry context between harnesses.** Save conversation history in one common format and resume supported context in another harness, using the model you choose.

  `git-harness sync` → `git-harness run --harness claude`

- **Message a running agent.** Send work through its native transport, with a verified tmux fallback when native delivery is unavailable. Messages reach the existing conversation.

  `git-harness message --target agents/developer/1 "Review the failing tests"`

- **React to file changes.** Watch project files or logs and notify an agent when they change.

  `git-harness watcher --path "src/**/*.py" --message "Review changed code" --background`

- **Schedule follow-ups.** Send recurring reminders at intervals or on a cron schedule.

  `git-harness timer --every 5m --message "Check unfinished work" --background`

- **Find and check agents.** Address an agent by its project or role directory; check whether it is idle, busy, waiting or offline.

  `git-harness check --target agents/developer/1 --json`

- **Start or resume sessions.** Launch a supported harness interactively, using saved context when enabled.

  `git-harness run --harness codex`

- **Clean up automation.** Stop watchers and timers, including orphaned workers from old sessions, while keeping the agents and their history.

  `git-harness stop --gc`


Examples assume configured sessions; exit the source harness before switching.
The CLI does not call a model to coordinate agents. Native delivery comes first;
tmux fallback pastes the message and sends Enter separately. Possible delivery
without confirmation is reported as uncertain and is not retried automatically.

## Supported harnesses

| Harness | Verified native version | Integration |
|---|---|---|
| Codex | 0.165.0 | Owned embedded TUI |
| Claude Code | 2.1.295 glibc | Opt-in Channels; verified idle tmux fallback |
| OpenCode | 2.0.23 | Configured native TUI/service |
| Pi | 0.80.6 | Configured native extension |
| Antigravity | 1.5.20 | Configured native TUI commands |

These integrations are verified on **Linux ARM64** in the listed modes.
History transfer has [documented losses](works/docs/history.md), including some
Antigravity replies displayed but not saved by the native client.
Portable CLI tests cover Linux/macOS with Python 3.11–3.13; native macOS and
Windows support are not advertised.

**Tmux fallback** requires an adapter to verify safe, idle terminal input after
definite native non-delivery. It does not add support for other harnesses;
those need their own adapter.

## Agent identity: one registration file per directory

A registration JSON connects a project or agent directory to its conversation.
The default path is `.harness/agent.json`; set `GIT_HARNESS_DIR` and
`GIT_HARNESS_FILE` to change those names. Configured native integration maintains
this file automatically. For example:

```json
{
  "agent_id": "curious-fox-a82f",
  "harness": "claude",
  "codex": {"session_id": "thread-A"},
  "claude": {"session_id": "session-B"}
}
```

`agent_id` labels this registered runtime; it changes for a new runtime or harness.
`harness` selects the current or last-used harness. Each harness object retains its
native `session_id`; optional fields record transport endpoints or a tmux pane.
The file identifies the session; `check` verifies whether it is actually available.
History lives separately in the adjacent `history/` directory when enabled.

Pass a directory to `--target` or `--from`: the CLI finds its configured
registration file. You can also pass the JSON file explicitly.

## How it connects

```mermaid
flowchart TD
    sender["You, scripts, agents, watchers and timers"] --> cli["Git Harness CLI"]
    cli --> registration["Target directory → registration JSON"]
    registration --> adapter["Selected harness adapter"]
    adapter -->|Native transport| tui["Existing TUI conversation"]
    adapter -->|Definite non-delivery + verified safe input| tmux["tmux: paste, then Enter"]
    tmux --> tui
    adapter <-->|sync / run| history["Common portable history"]
```

## Working with agents

Give each agent its own launch directory, such as `agents/manager/1` and
`agents/developer/1`. Configure and start each session there, then send work
from your project root:

```sh
git-harness message \
  --target agents/developer/1 \
  --from agents/manager/1 \
  "Fix the failing parser tests and report the result."
```

The directory selects the registered conversation; `--from` gives it a reply
target. You can keep using each agent's normal TUI alongside these messages.

### How we maintain this project

Approved [specifications](specs/current/git-harness/SPEC.md) define behavior.
The manager plans [tasks](tasks/), a developer implements them, and an independent
reviewer verifies the results: **work → review → done**.
Substantial changes need owner approval; accepted changes update the current
specs and move to the archive. [Probes](probes/) hold experiments and evidence;
Git and task reviews preserve the history.

## Get started

Install [uv](https://docs.astral.sh/uv/) and a supported native client.
From your project directory:

```sh
uv tool install git-harness
git-harness config --harness codex
git-harness run --harness codex
```

Before the first PyPI publication, install the tested release wheel instead.
Grant normal client project/hook trust when prompted. `git harness` is an
alternative command; `git-harness prime` shows examples and `COMMAND --help`
lists options. Use explicit `sync` to enable portable history.

## Guides

[Setup](works/docs/configuration.md) · [History and limitations](works/docs/history.md) ·
[Message delivery](works/docs/delivery.md) · [Watchers](works/docs/watchers.md) ·
[Timers](works/docs/timers.md) · [Testing](works/docs/testing.md) · [Publishing](works/PUBLISHING.md)

Product source and development commands live in [`works/`](works/).
MIT licensed; adapted history code retains the [session-migrate notice](works/THIRD_PARTY_NOTICES.md).
