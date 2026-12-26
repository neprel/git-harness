# Git Harness

## Intent

Use one local CLI to register, start, resume, contact and monitor coding-agent sessions. Preserve conversation continuity when the user changes harnesses. Do not use an LLM to perform infrastructure operations.

## Scope

Support Codex, Claude Code, OpenCode, Pi and Antigravity CLI interactive local sessions. Use native messaging for all five built-in integrations, including Claude's local Inbox Socket. Retain shared tmux only for future adapters without native-send capability, never as a fallback for a disabled/unavailable built-in native path. Support Linux and macOS first. Keep Windows-compatible core code; do not claim Windows integration support until tests pass. Support regular projects and nested agent role/instance directories. One selected registration per target directory. The descriptor agent_id identifies that logical target across ordinary restarts and harness/session switches; native discovery identifies current execution without duplicated Git Harness ownership or activation ledgers. Multiple native views are permitted under the native client's own mode-aware behavior; only the latest Git Harness selection is the target for messages and common-history synchronization.

## Compatibility

Support the required native contracts on Linux and macOS. Do not disable an
adapter solely because CPU architecture or installed harness release differs
from a previous CI run, or because native executable bytes have a different
hash. Use the actual OS APIs, process/session identity and native interface
contracts. Missing or incompatible required interfaces return the existing
unsupported, unknown or uncertain outcome as applicable; never fabricate
availability or retry possible admission.

CI verifies the latest published releases of all five harnesses. Exact observed
versions, architecture and artifacts belong in technical reports, not README or
current user documentation. Historical acceptance evidence retains its original
scope. FEATURE-003 R6 and FEATURE-011 R7-R8 define this policy.

## Interactive workflow

The user-facing integration target is the native interactive TUI already open
in a pane or terminal window, after normal integration configuration. Native
user launch and optional Git Harness run/resume are interactive workflows.
Check, message, watcher and timer address that registered existing conversation;
they do not replace it with an ACP/headless agent, new session or sender-side
model call. All five built-in integrations deliver through their native APIs; Claude uses its local Inbox Socket. Shared tmux fallback is reserved for future adapters declaring no native SEND capability, with the existing verified literal paste and separate Enter contract. A built-in native failure or missing configuration never grants fallback eligibility.
Record actual configured-mode and terminal limitations separately. A tmux-only or
owned-run test does not prove every standalone-window attachment mode.

Saved named watcher/timer definitions, generic filesystem inactivity notifications and project-local MCP tools extend the same local operations. MCP run explicitly creates a NEW tmux window for the ordinary managed interactive command; message/check never launch a replacement. MCP is stdio, not a remote daemon or another agent registry.

## Operating environment

Git Harness is a local, single-user engineering tool used in a trusted environment.
Its runtime must prevent ordinary mistakes, stale sessions, PID reuse, duplicate
workers, concurrent publication and history loss. It is not a boundary against a
malicious local user who can replace the tool, its configuration or native clients.
Use normal file permissions and native trust/consent; store no credentials in
tracked metadata. Do not add executable attestation, binary self-hashing,
nonce-challenged enrollment or adversarial filesystem proof machinery.

## Architecture

CLI -> command implementations -> shared services -> harness implementations. The harness registry selects one adapter by name. An adapter provides discovery, probe, launch, delivery, history read/write and integration configuration capabilities. Do not require every adapter to implement an unsupported capability. Return a clear unsupported result. Keep tmux as a shared transport, not a harness. Do not create a central daemon, database, agent registry, workflow engine or detached background history service. The managed parent performs one periodic history collection every five seconds, with startup catch-up; no separate Keeper or observer process. Use subprocess argument arrays, not shell evaluation. Bound transport, setup and cleanup operations; never put a total deadline on an interactive session or busy-poll its lifetime. Do not launch an agent during message delivery or availability checks.

## Source layout

Product files belong in `works/`: source, tests, documentation, scripts, `pyproject.toml` and `uv.lock`. Run product commands from `works/`. Keep `.github/workflows/` at the repository root. Keep agents, specifications, tasks and probes outside `works/`. Do not create a nested Git repository.

Module paths in these specifications are relative to `works/src/git_harness/` unless stated otherwise. Use this source layout. Each command MUST have a separate Python module. Each harness MUST have a separate Python package. Keep its integration resources in that package.

```text
works/src/git_harness/
    __init__.py
    __main__.py
    cli.py
    commands/
        __init__.py
        base.py
        config.py
        prime.py
        init.py
        check.py
        run.py
        stop.py
        sync.py
        message.py
        watcher.py
        timer.py
        mcp.py
    harnesses/
        __init__.py
        base.py
        codex/
            __init__.py
            adapter.py
        claude/
            __init__.py
            adapter.py
        opencode/
            __init__.py
            adapter.py
            plugin.ts
        pi/
            __init__.py
            adapter.py
            extension.ts
        antigravity/
            __init__.py
            adapter.py
    session.py
    history.py
    delivery.py
    processes.py
    tmux.py
```

Keep the common portable event model and history storage in history.py. Keep native history read/write in the harness packages. Do not create a common directory of native history converters. Additional private modules inside a harness package are permitted when necessary (for example, history.py for a large native converter). Keep adapter.py as the public implementation of the common interface. Additional harness-specific resources belong in the same package. Use package resource APIs to load these files. Install resources at the native paths required by each harness; source filenames do not define native installation paths.

Use explicit command and harness registries. Keep cli.py limited to parser setup, shared options, dispatch and common error handling. Use shared functions for operations used by more than one command. Internal operations continue to share services rather than invoke another parser or spawn this CLI. At the external FEATURE-013 MCP boundary, isolated installed CLI subprocess calls are permitted where needed to preserve stdin/stdout, public invocation and global-state isolation; do not call cli.main on MCP streams or reuse this exception for trigger delivery/internal adapter operations. Native hooks and plugins can invoke the public CLI. Do not add a generic plugin framework, service container or dynamic discovery system.

## Features

| File | Subject |
|---|---|
| FEATURE-001.md | CLI and distribution |
| FEATURE-002.md | Registration, target and lifecycle |
| FEATURE-003.md | Message delivery and adapter contract |
| FEATURE-004.md | Watcher, timer and process records |
| FEATURE-005.md | History synchronization and storage |
| FEATURE-006.md | Configuration and lifecycle integration |
| FEATURE-007.md | Codex |
| FEATURE-008.md | Claude Code |
| FEATURE-009.md | OpenCode |
| FEATURE-010.md | Pi |
| FEATURE-011.md | Verification and release |
| FEATURE-012.md | Antigravity CLI |
| FEATURE-013.md | Project-local MCP access to the CLI |

## Common rules

The package MUST NOT make LLM calls. The receiving harness can use inference to process a message. The CLI MUST work without AGENTS.md or skills. Keep configuration local. Use atomic saves and short OS serialization for actual publications, not long-lived launch ownership or proof of prior shutdown. Native discovery/current in-process association replaces duplicated ownership/activation records; no renamed substitute ledger is permitted. A real live session produces an advisory continue/cancel choice, not a Git Harness lifetime lock. Supported read-only stable-prefix exports may occur during activity; never overwrite an active native conversation. Preserve established native launch/exit behavior; no new shared-daemon or attachment architecture is required. Existing captured-session OpenCode managed exit preparation remains under FEATURE-003 R5. Do not remove conversation history. Do not bypass harness trust or approval. Keep stdout machine-readable when JSON output is requested; send diagnostics to stderr. Do not print transcript contents or secrets in diagnostics. Use current native recipient evidence for actions; stale/missing/previous-boot private records never become a permanent launch veto. Native submission success is distinct from model completion; short output and remaining real failures follow FEATURE-001/003.

## Status

Released as `git-harness 1.0.0` on 2026-12-05 after independent TASK-016 acceptance. Adapter support follows the required contracts, OS capabilities and configured modes above. See SOURCES.md for reference material and TASK.md for task dependencies and release evidence.

## Defaults

FEATURE-001 R6 defines all public parameter and environment defaults. Use this contract in code, help and tests. Generate hook configuration in Python; do not ship JSON hook or settings templates.

## Automated verification and release

Use FEATURE-011 R6-R9 for the portable test suite, native mock-provider acceptance and GitHub Actions workflows. Use public hosted runners. Do not use real model inference for required tests. Use PyPI Trusted Publishing with owner approval. See PUBLISHING.md for owner setup. Keep test infrastructure out of the runtime package.

CHANGE-023 history ordering/storage follows FEATURE-005: timestamp-oriented collection and event-identity union replace persistent read checkpoints and strict divergent-tail admission. Native conversations are never rewritten by this merge. No agent-runtime/index-runtime families or renamed owner stores are generated.
