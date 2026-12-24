# Git Harness

**Send work to coding agents, automate follow-ups and continue supported context across tools.**

One CLI and local MCP tools for **Codex, Claude Code, OpenCode, Pi and Antigravity**.
Address a conversation by its directory, even from another terminal or agent.
Git Harness coordinates your installed clients; it makes no model calls itself.

```mermaid
flowchart LR
    caller["You, scripts or agents"] --> address["CLI / MCP: target directory"]
    automation["Watchers and timers"] --> address
    address --> session["Running agent conversation"]
```

## Start

Requires [uv](https://docs.astral.sh/uv/), Python 3.11+ and an installed, normally
initialized client. Install [published 1.0.8](https://pypi.org/project/git-harness/1.0.8/):

```sh
uv tool install git-harness
cd /path/to/your-project
git-harness run --harness codex
```

Approve the client's normal project and tool permissions. For other clients or
custom directories, follow [setup](works/docs/configuration.md).
Use [project-local MCP tools](works/docs/mcp.md) for the same operations inside a client.

This checkout uses native messaging for all five clients; managed Claude runs
select Channels automatically. Install this checkout or a matching release for
that behavior. With 1.0.8, Claude messaging needs the
[explicit Channels launch](works/docs/configuration.md#installed-invocation-and-trust).
Native trust, development confirmation and organization policy still apply.

## Message a conversation

From another terminal in the same project:

```sh
git-harness message --target . "Run the tests and report the result"
```

```mermaid
flowchart LR
    text["message --target DIR"] --> conversation["Current native conversation"]
    conversation --> outcome["Check delivery outcome"]
```

A successful submission is not completed work. Claude and Pi can report delivery
unconfirmed even when a reply appears; check the conversation before retrying.
[Delivery outcomes and reply routing](works/docs/delivery.md).

## React to files or quiet time

```sh
git-harness watcher --path 'src/**' --message 'Review changed code' -b
```

```mermaid
flowchart LR
    files["Matching changes"] --> batch["Debounce a batch"] --> notify["Notify conversation"]
    files -. "inactivity: rearm" .-> quiet["Quiet period: one reminder"] --> notify
```

Changes are batched, with paths relative to the recipient. Alternatively choose
`--inactive-for 10m`: one reminder after quiet, rearmed by a matching change.
These are separate modes. [Watcher options](works/docs/watchers.md).

## Save scheduled follow-ups

```sh
git-harness timer --every 1h --name hourly --save --message 'Check progress' -b
```

```mermaid
flowchart LR
    saved["Saved definition"] -->|"next run restores"| due["Due interval / cron tick"]
    due --> notify["Notify conversation"]
```

The first hourly tick is due after an hour. Ticks waiting for readiness coalesce;
missing saved timers restore once on the next managed run. `stop` keeps its definition; `--remove hourly`
stops its verified execution before deleting it. [Timers](works/docs/timers.md).

## Continue in another client

Exit the source normally, then run:

```sh
git-harness run --harness claude
```

```mermaid
flowchart LR
    exit["Normal source exit"] --> checkpoint["Checkpoint"]
    checkpoint --> destination["Continue in destination"]
    checkpoint -. "explicit Git handoff" .-> checkout["Commit / checkout files"]
    checkout --> destination
```

History has [documented losses](works/docs/history.md) and is ignored by Git by
default. Sharing requires explicit Git inclusion/checkout; it does not transfer
live sessions or account files. [Git handoff](works/docs/history.md#git-handoff).

## Limits and guides

- Native setup and policy control availability. [Verified modes and limits](works/docs/testing.md).
- Native-only messaging has no terminal fallback for these five clients;
  shared guarded terminal delivery is reserved for future clients without native messaging.
- [CLI](works/docs/cli.md) · [Saved automation](works/docs/cli.md#saved-watcher-and-timer-definitions) ·
  [Product overview](works/README.md) · [Publishing](works/PUBLISHING.md)

Source, tests, docs and development commands live in [`works/`](works/).
[Specifications](specs/current/git-harness/SPEC.md) define behavior.
MIT licensed; see [third-party notices](works/THIRD_PARTY_NOTICES.md).
