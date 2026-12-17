# Git Harness

**One CLI for your coding-agent sessions. Keep agents connected and context portable.**

Git Harness connects local Codex, Claude Code, OpenCode, Pi and Antigravity
sessions. Address a running agent by its directory, send work from another
terminal, and carry supported conversation history when you switch harnesses.
The CLI is deterministic; it does not call a model to coordinate agents.

- **Reach the right conversation.** Check availability and message an existing TUI.
- **Automate routine follow-ups.** Watch files or schedule messages with timers.
- **Keep your work moving.** Checkpoint context and resume it in another supported harness.
- **Stay in control.** Stop owned watchers/timers without killing the harness or deleting history.

## Quickstart

Install [uv](https://docs.astral.sh/uv/) and a supported native client. From your project:

```sh
uv tool install git-harness
git-harness config --harness codex
git-harness run --harness codex
```

You can pass a downloaded release wheel to `uv tool install` instead of the
package name. Grant the client's normal project/hook trust when prompted;
configuration does not bypass it. `git harness` works as an alternative command.
Run `git-harness prime` for examples or `git-harness COMMAND --help` for options.
The [CLI reference](https://github.com/neprel/git-harness/blob/main/works/docs/cli.md)
explains parameters, defaults, results, errors and an agent operation sequence.

## One project, two agents

Keep a manager in `agents/manager/1` and a developer in `agents/developer/1`.
After configuring and starting both sessions in their launch directories,
send work from the project root:

```sh
git-harness message \
  --target agents/developer/1 \
  --from agents/manager/1 \
  "Fix the failing parser tests and report the result."
```

The message addresses the developer's registered conversation. The `from` value
gives it a reply target; delivery does not launch a replacement agent. To change
harnesses later, use `run` with the documented ownership checks. Normal managed
run enables shared history automatically; explicit `sync` is also available. See the [context guide](https://github.com/neprel/git-harness/blob/main/works/docs/history.md).

To continue on another computer, exit the source harness normally, commit/push
the shared history, pull it on the receiving computer, and run the chosen harness.
It receives the saved conversation using the receiving profile and model; no
separate export/import is needed. Keep ignored runtime and native account files
local. Review conversation content before sharing it through Git.

## Five harnesses, explicit boundaries

| Harness | Required configured mode |
|---|---|
| Codex | Owned backend and embedded remote TUI |
| Claude Code | Explicit Channels opt-in; verified idle tmux fallback |
| OpenCode | Native TUI plugin and captured service/API |
| Pi | Native extension and captured package entry |
| Antigravity | Native TUI status/Stop hooks and local API |

Adapters use Linux/macOS process and Unix interfaces. Compatible application
releases are not selected by version, executable hash or CI CPU allowlists.
Unknown ownership, changed required interfaces and unsafe input still refuse.
Verification provisions the latest official clients and records actual versions
and artifacts in technical reports. Existing native jobs use private Linux ARM64
Docker and disposable hosted macOS Intel; this does not establish every terminal,
attachment mode or architecture. Python 3.11+ is required; portable CI covers
Linux/macOS on 3.11–3.13. Windows integration remains unverified. See the
[verification scope](https://github.com/neprel/git-harness/blob/main/works/docs/testing.md#hosted-macos-native-verification)
for test environments, actual evidence and release gates.

Admission can be uncertain; do not retry blindly. History transfer has explicit
losses: for example, displayed Antigravity trigger replies can be absent from
persisted Native and portable history. The guides explain the exact boundaries.

## Go further

- [Setup and nested projects](https://github.com/neprel/git-harness/blob/main/works/docs/configuration.md)
- [Delivery and uncertainty](https://github.com/neprel/git-harness/blob/main/works/docs/delivery.md)
- [Watchers](https://github.com/neprel/git-harness/blob/main/works/docs/watchers.md) · [Timers](https://github.com/neprel/git-harness/blob/main/works/docs/timers.md)
- [Compatibility tests](https://github.com/neprel/git-harness/blob/main/works/docs/testing.md) · [Owner publishing guide](https://github.com/neprel/git-harness/blob/main/works/PUBLISHING.md)
- [Developer interfaces and adding an adapter](https://github.com/neprel/git-harness/blob/main/works/docs/interfaces.md)

MIT licensed. Portable history adaptation retains the upstream
[session-migrate notice](https://github.com/neprel/git-harness/blob/main/works/THIRD_PARTY_NOTICES.md).
