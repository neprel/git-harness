# Git Harness

**Keep local coding agents connected and supported context portable.**

Git Harness addresses existing Codex, Claude Code, OpenCode, Pi and Antigravity
conversations by directory. Message another agent, watch a worktree, schedule a
follow-up, or resume supported history in another harness. The CLI is deterministic;
it does not call a model to coordinate agents.

This guide describes the current checkout. Install the checkout below or use a
release whose matching documentation includes the described behavior. Published
1.0.8 needs explicit native Claude Channels selection; this checkout uses the
Native Inbox Socket without development Channels.

## Install and run

Install [uv](https://docs.astral.sh/uv/) and Python 3.11+. Install and normally
initialize your chosen native client separately. From this checkout's `works/`:

```sh
uv tool install --force .
cd /path/to/your-project
git-harness run --harness codex
```

For a published package, use `uv tool install git-harness`; a downloaded release
wheel can also be passed to that command. Keep the installed environment in place:
generated integrations use its direct Python/module entry. If it moves, rerun
configuration. `git harness` is an alternative command spelling.

`run` configures only the selected integration, enables common history and starts
or resumes the native TUI. Normal project/hook/tool trust is still required;
configuration grants no approvals and does not initialize an unused profile.
Preview setup with `git-harness config --harness codex --dry-run`.
Use `git-harness prime` for examples and `git-harness COMMAND --help` for options.

## Work with two agents

Create separate launch folders. Start a session in each, in separate terminals:

```sh
mkdir -p agents/manager/1 agents/developer/1
git-harness run --target agents/manager/1 --harness codex
# In another terminal, from the same project root:
git-harness run --target agents/developer/1 --harness opencode
```

Then address the developer from the project root:

```sh
git-harness message --target agents/developer/1 --from agents/manager/1   'Fix the failing parser tests and report the result.'
```

`from` supplies a reply target; it is routing information, not authentication.
Delivery uses the registered conversation and does not launch a replacement.
Check availability with `git-harness check --target agents/developer/1 --json`.
Accepted/exit0 means the supported Native submission completed, including a
successful void API call or complete socket submission without an extra receipt.
It does not prove policy acceptance, a reply or model completion. Partial/unknown
outcomes remain exit5 and are never retried automatically. See [delivery](https://github.com/neprel/git-harness/blob/main/works/docs/delivery.md).

## Save routine automation

From the project root, after the target is registered:

```sh
git-harness watcher --target agents/developer/1 --path 'src/**/*.py'   --message 'Review the changes' --name source-review --save --background
git-harness timer --target agents/developer/1 --every 1h   --message 'Check unfinished tasks' --name hourly --save --background
git-harness stop --target agents/developer/1 --timer hourly
git-harness timer --target agents/developer/1 --remove hourly
```

Plain starts are transient. `--save` persists typed named options and starts now;
ordinary stop keeps them, while `--remove` stops the associated verified execution
before deleting its definition. Missing saved triggers return once after fresh
registration on the next managed run. Stop during that run does not cause a restart.
New runs start fresh interval/quiet clocks and do not replay offline events.
A failed start keeps its saved definition; inspect check and target diagnostics
instead of assuming it is running.

For one reminder after quiet activity, use
`watcher --path 'tasks/**' --inactive-for 30m --message 'status?'`.
It sends once, then rearms only after new matching activity. It does not infer
whether an agent is working. Include/ignore paths use the command cwd;
notification paths use the recipient launch folder, including `..`.
[Watchers](https://github.com/neprel/git-harness/blob/main/works/docs/watchers.md) ·
[Timers](https://github.com/neprel/git-harness/blob/main/works/docs/timers.md) ·
[Saved lifecycle](https://github.com/neprel/git-harness/blob/main/works/docs/cli.md#saved-watcher-and-timer-definitions).

## Operate through MCP

Run `git-harness config --harness H` from the intended agent folder, choosing
codex, claude, opencode, pi or antigravity, then approve the named
`git-harness-tools` server/tools in that native client's normal project scope.
Claude's Native Inbox Socket is separate from general MCP. Setup removes only
recognized old owned Channels declarations and preserves Native inbound policy.

The stdio server exposes ten typed tools: config, prime, init, check, message,
run, sync, watcher, timer and stop. Worker tools detach; MCP disconnect does not
stop workers owned by the target. Interactive `run` requires tmux and opens a new
owned window. `run` preview opens none, and other tools do not require tmux.
Use returned check/attach information rather than relaunching a starting window.
[Five-client setup, examples and limits](https://github.com/neprel/git-harness/blob/main/works/docs/mcp.md).

## Continue context and keep state local

Normal managed runs collect supported persisted history before launch, on serial
five-second opportunities and on observable exit. To continue on another
computer, review and explicitly include intended portable index/JSONL files
(`git add -f` when untracked), commit/push, pull and run the chosen harness.
Generated `.harness/` rules ignore the whole local state directory by default;
Git Harness does no Git operation.
Do not force-add an entire runtime/history tree or copy native account files.
[Git handoff and losses](https://github.com/neprel/git-harness/blob/main/works/docs/history.md#git-handoff).

The descriptor, normally `.harness/agent.json`, retains native IDs and optional
saved definitions. `GIT_HARNESS_DIR`/`GIT_HARNESS_FILE` support custom names;
prefer directory targets for conventional layouts. Copied configuration/history
does not confer live process ownership. Direct callbacks remain lightweight; use explicit sync or the next managed run
for history collection. Both generated runtime families are removed; source/import
identity stays in existing descriptor fields.
Read [registration](https://github.com/neprel/git-harness/blob/main/works/docs/registration.md)
and [history](https://github.com/neprel/git-harness/blob/main/works/docs/history.md).

## Five harnesses, explicit boundaries

| Harness | Configured mode / important limit |
|---|---|
| Codex | Ordinary private backend/remote TUI for managed run; actual Native queue/recipient checks |
| Claude Code | Native Inbox for managed or configured existing TUI; normal Native trust/policy remains |
| OpenCode | Native TUI plugin and captured service/API |
| Pi | Native extension; completed supported submission is distinct from a later model reply |
| Antigravity | Native status callback and local API; parent history collection retains explicit losses |

Current native qualification uses private Linux ARM64 Docker and disposable
hosted macOS ARM64. Historical Intel results retain their recorded scope.
CI architectures and native artifact versions are not runtime admission lists.
Unknown ownership/interfaces or unsafe input still refuse; Windows and arbitrary
attachment modes remain unverified. Read the named startup/preflight reason when
a launch refuses. Deferred input reports its observed limitation; unknown input
is not proof of a busy turn or missing MCP consent.
[Verification scope and manual checks](https://github.com/neprel/git-harness/blob/main/works/docs/testing.md).

## Reference

[CLI](https://github.com/neprel/git-harness/blob/main/works/docs/cli.md) ·
[Setup and nested projects](https://github.com/neprel/git-harness/blob/main/works/docs/configuration.md) ·
[Developer interfaces](https://github.com/neprel/git-harness/blob/main/works/docs/interfaces.md) ·
[Owner publishing guide](https://github.com/neprel/git-harness/blob/main/works/PUBLISHING.md).

MIT licensed. Portable history adaptation retains the upstream
[session-migrate notice](https://github.com/neprel/git-harness/blob/main/works/THIRD_PARTY_NOTICES.md).
