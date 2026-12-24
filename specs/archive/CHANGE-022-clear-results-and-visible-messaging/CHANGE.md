---
id: CHANGE-022
title: Native-only built-in messaging, clear common CLI results and feature diagrams
status: applied
base_revision: 66d3af16e5e6959b1b328b6d3f986df845703ac2
---
# Confirmed owner intent
Owner requests meaningful common short success/error output without routine backend/path/transport jargon, and a more informative root README overview plus individual messaging/watcher/timer/history diagrams. On2026-12-24 owner explicitly rejected geometry work: Claude MUST use native Channels; do not emulate terminals or parse geometry for message delivery. Retain shared tmux literal paste/send followed by a separate Enter only for future unsupported harnesses. All five current integrations have declared native SEND; disabled/missing native setup is not future fallback eligibility.

Geometry implementation is DISCARDED, not deferred/backlog. Earlier staticPASSd4a09ad2 onaaa6f131 is superseded by this owner correction; it approves none of the current routing changes. No geometry or other product changes were implemented. Human-output/README intents remain.

# Discovery and causal bounds
See [aggregate](../../../probes/TASK-096-manual-delivery-and-cli-clarity/FINDINGS.md), [AG/Pi](../../../probes/TASK-096-manual-delivery-and-cli-clarity/ag-pi.md), [Claude historical/output](../../../probes/TASK-096-manual-delivery-and-cli-clarity/claude-output.md), [Channels feasibility](../../../probes/TASK-096-manual-delivery-and-cli-clarity/claude-channels.md). All research was read-only; no Native/client launch, message/API mutation, profile/state change or owner transcript/screen copy.
- AG currently has a same-user exact-executable live session in the selected destination HOME, so safe history-import refusal is valid. Original active/unknown subpredicate remains UNKNOWN. Improve diagnosis; do not import into an active profile, auto-close other sessions or add concurrent import.
- Pi sends once then cannot prove native admission. Visible receipt is compatible with uncertainty; integration challenge is not a native receipt. Keep uncertain exit5/no fallback/retry, improve wording only.
- Claude managed supervisor argv never selects development Channels on either fresh or resume startup. Configuration alone leaves the server inert. Correct this startup omission using the existing selection and native consent/policy. Historical exact visible-input refusal remains UNKNOWN; its synthetic geometry finding is factual but NOT selected implementation work.
- Existing001/002/003/007/008/011/012/SPEC explicitly permit built-in fallback or mandate human internals, so coordinate full replacements rather than layering contradictory rules.

# Scope / exclusions
Select existing Claude development Channels in managed fresh/resume argv; preserve native development warning, consent/project trust/account/org eligibility and direct-native explicit opt-in/inert behavior. Register actual native lifecycle even if messaging is unavailable; no endpoint wait blocks ordinary input. Probe/send use native metadata/current channel association only; no screen/composer/geometry path. Missing/busy/denied/notcurrent/postwriteunknown states remain truthful and cannot invoke terminal fallback.

Use existing adapter SEND capability in common routing: native-capable built-ins never fall back merely because native send returns unavailable/unsupported. Retain shared tmux transport/tests for a future no-SEND adapter; no new registry, adapter-name branch/policy flag framework or real future adapter. Keep existing kernel/pane/owner guards and literal completed paste followed by separate Enter. Interactive PTYs/tmux-hosted TUIs/MCP-created windows are not terminal message emulation and remain untouched except necessary routing tests.

Human default text common/short, safe details under existing verbose, machine JSON/hook/MCP fields and exit/status semantics stable. Explicit previews/dry-runs and essential setup/trust actions remain useful; native UI is not filtered. No new flag/messageJSON/logger/error catalog, native approval bypass, acknowledgement/reply tool, fallback after uncertain submission, owner-profile test, geometry/redraw/parser enhancement or new CI matrix. Exclusions are not future promises.

# Full proposed artifacts
| Artifact | Operation |
|---|---|
| specs/current/git-harness/SPEC.md | modify |
| specs/current/git-harness/FEATURE-001.md | modify |
| specs/current/git-harness/FEATURE-002.md | modify |
| specs/current/git-harness/FEATURE-003.md | modify |
| specs/current/git-harness/FEATURE-007.md | modify |
| specs/current/git-harness/FEATURE-008.md | modify |
| specs/current/git-harness/FEATURE-011.md | modify |
| specs/current/git-harness/FEATURE-012.md | modify |
| specs/current/git-harness/scenarios/FEATURE-001-clear-human-results.feature | add |

Full files are under git-harness/, preserve IDs/unaffected clauses; current files match recorded base, scenario absent. Updated exact static review/owner packet approval then one scoped task-estimate batch precede implementation. Old release1.0.8 immutable.

# Human examples
| Result | Default text |
|---|---|
| Verified accepted outcome | Message sent. |
| Messaging not selected/initialized | Message not sent: messaging is not enabled. Restart the agent to finish setup. |
| Native busy refusal | Message not sent: the agent is busy. |
| Connection not verified before send | Message not sent: the agent connection is unavailable. |
| Possible native write/no admission receipt | Delivery not confirmed. Check the conversation before retrying. |
| Known destination profile active | Cannot switch: another session is using this profile. Close it and try again. |
| Profile observation unknown | Cannot switch: profile availability could not be verified. Use --verbose for details. |

Wording must reflect actual supported state, not infer disabledpolicy/missingconfig from a missing URL. Retain safe specific setup/recovery actions where known. Claude Channels currently lacks native admission acknowledgement, so possible notifications may still return uncertain; never promise accepted just because startup/config/socket worked. Native organization policy may deny Channels while MCP tools connect. Do not auto-retry or add model reply correlation to make output green. Official [Channels reference](https://code.claude.com/docs/en/channels-reference) and [controls](https://code.claude.com/docs/en/channels#enterprise-controls) apply.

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


# Original proposed tasks and proportional verification (historical)
| Reserved task | Outcome | Initial points | Dependency |
|---|---|---:|---|
| TASK-097 | Claude managed Channels startup/native-only probe-send and capability-based built-in fallback exclusion; owning/Native tests and docs | 5 | approved revised022 |
| TASK-098 | Common short human CLI results and safe active/unknown/uncertain diagnosis; verbose/JSON/exit/quiet compatibility | 5 | approved revised022 |
| TASK-099 | Root README informative overview +four feature diagrams/commands/results/render/link checks | 3 | approved revised022 |
| TASK-100 | Accepted-work integration, next available patch/fresh artifacts/privacy and existing exact-source release readiness | 5 | TASK097–099 |

Initial18points are unagreed proposals;096research5 separate. Developer/reviewer required single estimate batch may revise on actual scope/comparables before code.097 tests fresh/resume exactargv/unchangedSID-env, no approval edits, Channels binding/generation/native notification/uncertainty; a recording terminal must see ZEROcapture/paste/Enter for every built-in missing/disabled/failed/uncertain native-send outcome. Generic future-noSEND transport keeps existing guarded literal-paste/separateEnter tests without a real future client or parser expansion.

Use existing isolated latest-client/mock Claude Channels cases onLinux/macOS for actual managed default startup/current publication/receiving turn and truthfulbusy/uncertain states; no ownerNative or newmatrix/allpairs. Keep registration/history/zero-turn/direct-inert/nativeconsent/policy negatives; source/config alone is not proof of native receipt. Commonoutput tests cover results/errors/streams/quiet/verbose/stableJSON and useractions without extraNative just forwording. README checks existingMermaid render/link/actualCLI examples, shortroot notguidewall.

Integration retains existingsevenjobs/fourportablecells/bothNative17adapter+3integration proofs with updated native-only expectations; no required functioning tmux fallback for current built-ins. Three complete same-final-main greens, exact build-only/offline29/source/resources/licenses/SDK/finalprivacy and independent readiness remain. After accepted readiness closes, manager applies/archives approved022 then authorized tag/TrustedPublishing/actualPyPIbytes+provenance/safehistorycleanup. No future action markedcomplete early or generic new approval hop forroutineexecution.

# Review and approval
At the original drafting checkpoint, the corrected packet was DRAFT pending affected independent review and exact owner approval; no product/current implementation or settled estimates. Prior geometry review is historical and superseded. Owner's native-Channels/future-only-tmux direction is confirmed; the earlier optional screen-state question is irrelevant to this design.

## Independent corrected static review — reviewer/1

**PASS after B1 correction**, exactbc7779e7e1e556162e9d3dd0f0e23064dfc46932. Reviewed all10artifacts at initialcorrected e1c9126240c3cbe81461999166c64ee19103d013, then only affected008/scenario changes plus nonsemantic007/008/012 EOF hygiene. All eight current contracts still equal base66d3, new scenario is absent and local links resolve. Only this Review section changed; product/current/task files and shared index are preserved. Earlier geometryPASS remains superseded; no implementation/owner approval follows.

B1 raised duringe1 review: retained008 “approval/partial-input refusal” and the scenario’s exact-input readiness could require forbidden Claude draft/screen recognition despite native-only Channels. Existing native probe exposes selected-session/connection/idle-busy, not exact composer content. Correctionbc7779e7 removes that unsupported draft-empty/partial-input promise, preserves native consent/org policy and busy/unavailable refusal, and scopes exact terminal safeguards to future003R3. Scenario now requires no native write/terminal attempt when built-in native connection/selected-session readiness is unverified. B1 is resolved; no duplicate Native/research or broader rewrite was needed.

Native policy is now consistent across SPEC/001priority/003/007/008/011/012: all known built-ins remain native-only even when native setup, platform or an operation is unavailable/Unsupported. Existing native SEND/probe boundaries govern routing without a new registry/Core-name branch; missing URL/runtime outcome cannot manufacture a future adapter. Future no-SEND fallback retains ONE shared kernel/pane/owner-safe literal paste, exact post-paste recheck and separate Enter, with existing uncertainty/no-retry guards. Registration metadata, ordinary PTYs/tmux-hosted TUIs and MCP-created windows remain distinct from message fallback.

Managed Claude fresh/resume explicitly selects the existing native development channel while retaining native warning/consent/project trust/account/org policy. Direct no-selection MCP remains inert and ordinary registration/history/zero-turn/cleanup remains valid even if messaging is unavailable. Current native notification may remainUNCERTAIN5 without an admission receipt; no acknowledgement/model reply, fallback, hidden retry or geometry/redraw framework is authorized. Recording-transport negatives and existing isolated latest-client Channels cases on bothOS provide proportional changed-mode coverage without new jobs/pairs or owner profiles.

Coordinated001/002/003 common human wording preserves accepted/deferred/unavailable/unsupported/uncertain truth, stderr/stdout/quiet, existingJSON/hook/MCP fields and exits. Explicit previews/setup/trust and known safe recovery remain useful; do not regex-filter native streams or arbitrarily erase diagnostics. Five README overview/feature flows retain submission-versus-completion, once/rearm inactivity, timer coalescing/restoration/no backfill, supported history losses/source exit and explicit Git inclusion. Existing render/link/CLI checks suffice, no generator/dependency/site required.

Reserved097–100/initial18points are planning only pending exact owner packet approval and the ONE bounded estimate batch. Existing seven jobs/fourportablecells, affected native properties and final same-SHA three-green/build-only/source-package/privacy/independent readiness remain required; accepted readiness precedes manager spec/tag/publication/cleanup. Release1.0.8/history remain immutable. No unresolved blocker/debt or extra questionnaire, approval layer, replay/proof artifact is added by this review.

Mind: applied owner NORM001 correction and07363875 native-fallback policy map; reused source/structural Channels and truthful-outcome findings. Geometry design is discarded, not a future item; historical refusal remainsUNKNOWN. B1/resolution captured here, no duplicate notes/private evidence. Static PASS is not implementation or release acceptance.

# Owner approval
Owner approved the corrected native-only/Channels packet on2026-12-24 (reply: approve), after independent PASS97beeb0c6af75a32199d5620de148e2e9711bd26 of bc7779e7e1e556162e9d3dd0f0e23064dfc46932. The nine proposed contract/scenario artifacts are frozen at that reviewed revision; this approval does not restore geometry scope. Earlier static geometry approval is superseded. TASK-097–100 created with initial pending estimates; one required scoped estimate batch and manager verification precede implementation. Existing1.0.8/product/current specs remain unchanged until authorized execution/application.

# Applied outcome
Applied2026-12-24 after successful closures096–101 (100 readiness closed67d14d67), independent final100 ACCEPT28325971 and owner approval of exactbc7779e7/PASS97beeb0c. All eight affected current files matched base66d3 immediately before application, the new scenario was absent, and all NINE full artifacts matched the owner-approved bytes. Copied only the listed eight replacements/one added scenario; archived this sameID without altering their approved content. Geometry remains discarded; no new contract/gate/Native/source implementation or owner-state change.

Qualified product source is5d080849c24ea7538041864480dfc102893e66ad/version1.0.9: three complete seven-job greens516033a4/516266a1/516311a4 and exact build-only51644839086/fresh29/artifact17791804476/independent source-artifact/privacy readiness accepted. Case/version/carry/consent/privacy limits remain in closed tasks/FINDINGS; no lossless/receipt or future compatibility claim. Code fixes for AG loss/schema and Claude latest-history restore existing005 obligations without changing this frozen nine-artifact packet.

Delivery completed2026-12-24: annotated v1.0.9 remains bound to qualified5d; actual tag Release51647313689 succeeded and independent reviewer884fdadd verified both PyPI files/full bytes/digests/provenance against approved build-only17791804476 and tag17793640555 artifacts. ClosedTASK100 records safe known-container and local history/branch/PR cleanup, preservation of host private evidence/owner state/shared index, and local administrative integration without a public source push. All delivery obligations are complete. Existing1.0.8 tag/files and the nine frozen approved artifacts stay immutable.
