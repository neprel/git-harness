---
id: CHANGE-022
title: Clear common CLI results, geometry-aware messaging and informative feature diagrams
status: draft
base_revision: 66d3af16e5e6959b1b328b6d3f986df845703ac2
---
# Confirmed goal and scope
Owner on2026-12-24 requests investigation of preserved assistant/1 AG refusal, Claude deferred delivery and Pi visible receipt with confusing uncertainty; propose/implement meaningful short common CLI success/error text without routine adapter/internal disclosure, and a more informative root README overview plus EACH messaging/watcher/timer/history diagram. Goal: understand outcomes at first glance while preserving actual safety and truth. This packet changes presentation policy and a bounded already-supported input-layout capability, not native trust or receipt guarantees.

# Sources and findings
[TASK-096 aggregate](../../../probes/TASK-096-manual-delivery-and-cli-clarity/FINDINGS.md), [AG/Pi](../../../probes/TASK-096-manual-delivery-and-cli-clarity/ag-pi.md), [Claude/output](../../../probes/TASK-096-manual-delivery-and-cli-clarity/claude-output.md). Released source0b22/installed1.0.8 verified; owner state read only in memory/structural facts, no Native/message/API mutation or transcripts/screens/profile copies.
- AG: current same-profile native process makes protective import refusal valid. Original failed active/unknown subpredicate remains UNKNOWN. Improve meaningful active/unverified diagnosis; never import into an active profile or stop unrelated sessions.
- Pi: send invokes once then returns uncertainty because native public API supplies no correlated admission. Visible receipt is compatible. Wording changes, not invented success/new receipt implementation.
- Claude: exact reported reason occurs before send when safe visible input observation fails. Historical subpredicate remains UNKNOWN. Concrete synthetic same-known-layout120x40 passes/110x66 fails supports a geometry-aware improvement; retained processes ended, today's geometry is not a historical screen. Preserve all input/owner/mode/stability checks.
- Presentation: current003R4 explicitly mandates target/transport output;001 error/init and002check need coordinated replacement. Existing code is not violating its old formatting contract.

# Now / excluded / decisions
Now: the bounded geometry matcher, common human operational results and clear diagnosis, accurate guide limits, visual README. Existing --verbose details and existing JSON/check/sync/hook/MCP structured fields/exit codes stay; native TUI output, explicit plans/dry-runs and needed trust instructions are not filtered. No new flags, error catalog framework, logging service, native session/approval bypass, Pi receipt invention, profile auto-close, concurrent-profile import mechanism, ordinary-terminal injection, redraw optimization, new job/matrix or real owner-profile test. Exclusions are not future commitments.

# Full proposed artifacts
| Artifact | Operation |
|---|---|
| specs/current/git-harness/FEATURE-001.md | modify |
| specs/current/git-harness/FEATURE-002.md | modify |
| specs/current/git-harness/FEATURE-003.md | modify |
| specs/current/git-harness/scenarios/FEATURE-001-clear-human-results.feature | add |

All full files under git-harness/; preserve IDs/unaffected clauses. Current artifacts still equal recorded base; new scenario absent. Independent static review and owner exact-packet approval precede implementation, then one required scoped estimate batch. No product files changed by this draft.

# Concrete default examples
| Situation | Proposed default |
|---|---|
| Message accepted | Message sent. |
| Idle input not verified before send | Message not sent: input readiness could not be verified. |
| Offline | Message not sent: the agent is offline. |
| Pi/no confirmed admission | Delivery not confirmed. Check the conversation before retrying. |
| Known profile in use | Cannot switch: another session is using this profile. Close it and try again. |
| Profile observation unknown | Cannot switch: profile availability could not be verified. Use --verbose for details. |

Keep a safe useful action where known; do not replace all failures with generic text, regex-strip arbitrary adapter reasons or lose OpenCode manual recovery. Human check summarizes agent state/triggers/history, not selected backend identity; JSON retains it for consumers. Useful names/counts/event paths remain. Required setup can name the requested client when essential; this is not arbitrary backend disclosure.

# README visual design
One informative overview: caller or agent→CLI/MCP→directory-selected running conversation; file/schedule inputs feed messaging, normal exit/history checkpoint feeds next client. Five client names appear once as supported choices, not repeated backend implementation boxes.

Each of four compact feature blocks combines one runnable command, one concrete result and one diagram. Illustrative flow content (not a product README edit):

```mermaid
flowchart LR
    sender[You or another agent] --> request[Message a target directory]
    request --> conversation[Existing conversation]
    request --> outcome[Sent / not sent / unconfirmed]
```

```mermaid
flowchart LR
    files[Selected files] --> matching[Matching changes]
    matching --> batch[Debounce and batch]
    batch --> notification[Notify the agent]
    matching --> quiet[Quiet period]
    quiet --> once[One inactivity reminder]
    once --> rearm[Next matching change rearms]
```

```mermaid
flowchart LR
    schedule[Interval or cron] --> tick[Next scheduled tick]
    tick --> message[Notify current agent]
    saved[Saved definition] --> restart[Restore on next managed run]
    restart --> schedule
```

```mermaid
flowchart LR
    source[Source conversation] --> exit[Normal exit]
    exit --> checkpoint[Supported portable history]
    checkpoint --> destination[Start another client]
    destination --> continued[Continue supported context]
```

These are user flows, not promised unconditional outcomes: messaging admission≠completion; watcher quiet reminder fires once/rearms on activity; busy timers coalesce; saved definitions restore once, no offline backfill; history has losses/explicit Git inclusion and source must exit. Keep quickstart near top, short bullets, current PyPI reference and detailed guide links. Render Mermaid with existing tooling/browser, check links/examples, no new dependency. Reuse accurate existing text, do not reintroduce stale version/platform/runtime-label claims from older README.

# Proposed tasks and verification (not active)
| Reserved task | Outcome | Initial points | Dependency |
|---|---|---:|---|
| TASK-097 | Claude actual-geometry exact matcher/owning negatives/changed-mode Native evidence and guide bounds | 5 | approved022 |
| TASK-098 | Common human CLI results and precise protected-profile/uncertainty diagnostics; verbose/JSON/exit/quiet compatibility | 5 | approved022 |
| TASK-099 | Root README informative overview + four feature diagrams/commands/results/render/link checks | 3 | approved022 |
| TASK-100 | Integrate accepted work/docs, fresh next available patch/packages/privacy, existing exact-source release readiness | 5 | TASK097–099 |

Initial proposal18points, research0965 separate. Developer/reviewer single estimate batch may revise with comparables before code. Manager owns task/DAG/normal CI/publication; no new matrix/branch/PR. Geometry controls cover original and resized known frame plus wrong input/cursor/footer/menu/geometry/owner negatives. Actual changed Claude mode qualifies using existing isolated latest-client/mock cases on Linux/macOS, not owner sessions or new all-pairs. Output contract tests cover typed outcomes/status/streams/quiet/verbose/JSON and actionable guard errors without new Native replay solely for wording. README uses actual rendering/link/CLI examples.

Integration preserves seven jobs/four portable cells/both native suites; final docs-inclusive patch needs three complete same-final-main greens, fresh build-only offline29/source/resources/licenses/SDK/artifact privacy and independent final readiness. Current1.0.8 immutable; next patch availability checked at preparation/publication. After accepted readiness closure manager applies/archives exact approved022 then performs authorized tag/Trusted Publishing, actual PyPI bytes/provenance verification and safe cleanup. No future actions marked complete early; no additional approval or repeated diagnostic gate for routine authorized work.

# Review and approval
Draft concrete packet ready for independent static review; owner functional intent confirmed but exact packet is not yet approved. Research status/classifications/limits must remain explicit, no guessed old incident fix. Owner's optional Claude-visible-state question is pending and can refine historical interpretation, not authorize unsafe input.
