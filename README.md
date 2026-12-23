# Git Harness

One deterministic CLI for local Codex, Claude Code, OpenCode, Pi and Antigravity
sessions. Send work to a registered conversation, automate follow-ups and carry
supported history between harnesses. Git Harness makes no model calls itself.

This README describes the current checkout. Saved automation and general MCP
tools are newer than published 1.0.6; use a build from this checkout for those
features. Published releases have their own tagged documentation.

## What you can do

| Need | Command or guide |
|---|---|
| Send work and provide a reply address | `git-harness message --target agents/developer/1 --from agents/manager/1 "Run tests"` |
| Watch a worktree | `git-harness watcher --target agents/reviewer/1 --path 'src/**' --message 'Review changes' -b` |
| Ask once after a quiet period | `git-harness watcher --path 'tasks/**' --inactive-for 30m --message 'status?' -b` |
| Keep a named schedule across managed runs | `git-harness timer --every 1h --name hourly --save -b` |
| Use the same operations as native MCP tools | [Project-local MCP setup](works/docs/mcp.md) |
| Continue supported conversation history | [Exit, commit selected history, pull and run](works/docs/history.md#git-handoff) |
| Inspect or stop automation | `git-harness check --json` / `git-harness stop` |

Examples run in your own project with an already registered target unless stated
otherwise. A delivery receipt is admission, not model completion; an uncertain
result must not be retried blindly.

## Install and start

Requires [uv](https://docs.astral.sh/uv/), Python 3.11+ and the selected native client
installed and normally initialized. For the current checkout:

```sh
cd works
uv tool install --force .
cd /path/to/your-project
git-harness run --harness codex
```

For a published release, use `uv tool install git-harness` and its matching tagged
docs. `run` ensures the selected local integration and enables common history;
normal native project, hook and tool trust still belongs to you. It does not
initialize an unused native profile or grant approvals. Preview with
`git-harness config --harness codex --dry-run`; `git-harness prime` prints examples.

## Automation that stays under your control

A transient watcher/timer ends with its worker. Add `--name NAME --save` to persist
its typed definition in the target descriptor and start it now. Stop keeps the
definition; `watcher --remove NAME` or `timer --remove NAME` stops its verified
saved execution before deletion. A later managed `run` restores missing saved
triggers once after fresh registration, without restarting a manually stopped
worker during that run. See [saved automation](works/docs/cli.md#saved-watcher-and-timer-definitions).

Watcher include/ignore paths resolve from the command's startup directory.
Notification paths are relative to the recipient's launch directory, including
`..`; saved paths retain that recipient-relative meaning. Inactivity sends one
reminder, then needs new matching activity to rearm. It does not infer task status.

## Identity, history and supported modes

Keep one registration per agent launch directory, normally `.harness/agent.json`.
`GIT_HARNESS_DIR` and `GIT_HARNESS_FILE` change those names. The descriptor keeps
`agent_id`, selected `harness`, native session IDs and optional saved `triggers`;
`check` obtains current availability rather than trusting saved IDs or a pane.
Prefer directory targets for the normal layout; explicit files and nested/custom
layouts follow the [CLI path rules](works/docs/cli.md#paths-registration-and-environment).

Native delivery comes first. Safe tmux fallback requires fresh verified visible
TUI ownership and input; it is not enabled by a pane label alone. The MCP `run`
tool instead creates a new owned tmux window; other tools do not require tmux.

Normal managed exit checkpoints supported history and cleans original workers.
Direct-native sessions have narrower checkpoint/cleanup rules. History is ignored
by default; explicitly include only intended portable files when sharing through
Git. Never include private runtime or native account files. [Losses and Git handoff](works/docs/history.md)
remain explicit, including displayed Antigravity replies absent from native storage.

Current configured native tests use isolated Linux ARM64 and hosted macOS ARM64;
older Intel evidence retains its own scope. These are test environments, not CPU
or native-version admission lists. Windows and arbitrary attachment modes remain
unverified. See [verification and manual checks](works/docs/testing.md).

## Development and guides

Product source, tests, docs and builds live in [`works/`](works/).
[Specs](specs/current/git-harness/SPEC.md) and approved changes define behavior;
[tasks](tasks/) authorize work. An independent reviewer accepts; the manager closes:
**work → review → done → close**. Substantial changes require owner approval.
Git/task reviews and [probes](probes/) retain material evidence.

[Product overview](works/README.md) · [CLI](works/docs/cli.md) · [Setup](works/docs/configuration.md) ·
[MCP](works/docs/mcp.md) · [Delivery](works/docs/delivery.md) · [Watchers](works/docs/watchers.md) ·
[Timers](works/docs/timers.md) · [Publishing](works/PUBLISHING.md)

MIT licensed; see [third-party notices](works/THIRD_PARTY_NOTICES.md).
