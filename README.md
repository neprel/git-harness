# Git Harness

**Message coding agents, save follow-ups and carry supported context between tools.**

One CLI and local MCP tools for **Codex, Claude Code, OpenCode, Pi and Antigravity**.
Git Harness routes work; it makes no model calls itself.

```mermaid
flowchart TD
    sender["You, scripts or agents"] --> core["Git Harness CLI / MCP"]
    automation["Watchers and timers"] --> core
    core -->|message / run| native["Coding sessions"]
    core <-->|sync / resume| history["Portable history"]
```

## Start

Requires [uv](https://docs.astral.sh/uv/), Python 3.11+ and an installed, normally
initialized native client. Install the [published package](https://pypi.org/project/git-harness/1.0.7/):

```sh
uv tool install git-harness
cd /path/to/your-project
git-harness run --harness codex
```

Approve the client's normal project, hook and tool trust when prompted.
See [setup](works/docs/configuration.md) for other clients and custom layouts.

## Put it to work

Use another terminal in the same project while the session is running:

- **Send work to that conversation.**

  ```sh
  git-harness message --target . "Run the tests and report the result"
  ```

- **React to source changes.**

  ```sh
  git-harness watcher --path 'src/**' --message 'Review changed code' -b
  ```

- **Save an hourly reminder across managed runs.**

  ```sh
  git-harness timer --every 1h --name hourly --save -b
  ```

- **Ask after a quiet period:** [one-shot inactivity reminders](works/docs/watchers.md).
- **Switch clients:** exit the source, then `git-harness run --harness claude`.
  Read the [history and Git handoff guide](works/docs/history.md#git-handoff).
- **Use these operations inside a native client:** [project-local MCP tools](works/docs/mcp.md).

## Know the boundaries

- A receipt means admission, not model completion. Do not blindly retry an
  uncertain delivery. [Delivery rules](works/docs/delivery.md).
- Saved definitions survive `stop`; removal stops their verified execution before
  deletion. [Automation lifecycle](works/docs/cli.md#saved-watcher-and-timer-definitions).
- History has [documented losses](works/docs/history.md) and is ignored by Git
  by default. Share selected portable files explicitly; keep private account files local.
- Native support depends on the configured mode. [Verified platforms and limits](works/docs/testing.md).

## Guides and development

[Product overview](works/README.md) · [CLI](works/docs/cli.md) ·
[Watchers](works/docs/watchers.md) · [Timers](works/docs/timers.md) · [Publishing](works/PUBLISHING.md)

Source, tests, docs and development commands live in [`works/`](works/).
[Specifications](specs/current/git-harness/SPEC.md) define behavior.
MIT licensed; see [third-party notices](works/THIRD_PARTY_NOTICES.md).
