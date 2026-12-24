# Claude input comparison and common human output

Reviewer/1, TASK-096 read-only contribution, 2026-12-24. Source is released1.0.8/0b22fb707515f769b3c4f7117c021aa4f286fb2c; selected source bytes checked unchanged. No product edit, Native/client launch, message, interrupt, profile/config/history write or owner screen/transcript copy. Only the selected default descriptor/private bindings and known-pane numeric geometry were observed; raw paths/IDs/profile values remain private.

## Supported boundary, classification and limits

`managed.py:168–220` first tries registered Channels. Owned-mode fallback verifies original child/helper/UID/cwd/profile/current private owner, then native metadata/liveness. The exact reported reason at212 means `available=True`, metadata was not busy, and `observation.capture_visible()` returned None BEFORE send. `delivery.py:107–119` then returns DEFERRED/exit3 before adapter.send. It proves no safe input observation, not a permission dialog, nonempty composer or actual send failure.

`observation.py:69–128` collapses several distinct failures to None: failed OS association, metadata, absent/invalid/nonforeground pane, malformed geometry, any full-frame/geometry/metadata/pane/process change, or composer mismatch. The default observer is TmuxTransport; it is not a generic ordinary-terminal reader. `tmux.py:225–253` requires captured pane/server, live ancestry/kernel foreground TTY, mode0/input-enabled. With no verified tmux endpoint and no successful native channel probe, an ordinary terminal cannot establish this fallback observation. Do not add terminal injection or infer readiness from process/TTY existence.

`channel.py:169–185` returns None for no registered URL, post-paste expected_input, failed verification or unavailable/non-idle-busy channel response. Therefore owned-input reason does not prove why Channels did not supply the primary observation. Registered endpoint absence is not proof a plugin/configuration file is missing; profiles were not read.

Selected-state observation now: default descriptor selects OpenCode with positively ended captured owner. Two retained Claude-owned bindings have private generations/history context and tmux pane+server endpoints, but no registered Channels URL/socket; both captured processes ended and neither is current. This does NOT establish endpoint-free ordinary-terminal mode for those retained bindings. Current registered pane is110×66, live/input-enabled/not in copy mode. That geometry belongs to today's selection, not a retained Claude failure-time frame. No failure-time input/cursor/menu/stability observation is available; current helper/profile or pane ownership cannot be retrospectively adopted.

Classification: historical Claude subpredicate/cause **UNKNOWN**. A concrete source capability limit is confirmed: `composer.py:25–74` only accepts120×40 and an exact known footer/composer/cursor. Unsupported size or harmless full-screen redraw can produce the same UNKNOWN as genuinely unsafe input. Existing FEATURE-012 R6 explicitly says a historical layout does not establish safety at all terminal sizes. This is a supported scoped improvement candidate, not evidence to relax exact comparison or retrodiagnose the owner incident.

## Python-only controls and minimum proposal

Ran in existing works environment, no source/test files written:
- Independently constructed blank40-row/120-column and66-row/110-column frames with exact-width borders, empty NBSP prompt, known footer and end cursor(2,height−3). The first matches; the latter does not, although the composer geometry is internally exact. No owner screen was used.
- Existing matcher still refuses wrong expected input, wrong cursor, unknown modal/footer and inconsistent geometry. A second existing-observer control uses identical empty input but changes only an unrelated upper status row: capture_visible returns None because full frames differ. Stable control passes. These separate observation loss from actual input content; neither establishes the historical branch.
- MessageCommand with synthetic DeliveryResults preserves accepted0/unavailable3/unsupported4/deferred3/uncertain5 and stdout-versus-stderr, but verboseTrue/False produce identical current strings.

Minimum runtime candidate for the approved packet: derive bounds from validated actual width/height for the SAME known composer grammar, exact literal whitespace/rows and cursor. Refuse insufficient space, wrapping/unsupported endings, unknown footer/modal, wrong input, changed geometry, lost foreground/owner and ambiguous observation. Do not merely delete the size guard; no guessed Unicode width/whitespace normalization. Keep two-observation stability and no-send-on-UNKNOWN. Full-frame redraw optimization is a separate question and is unnecessary for the minimum geometry change. No required=true override, channel fallback, extra Enter, timer increase or owner-terminal resize request.

Verification after scoped implementation authority: independent geometry positive plus wrong-input/menu/cursor/border/changed-size/owner negatives; retain original120×40 controls and Native-versus-tmux distinction. Actual changed-mode Native proof must use the existing isolated fixture at the selected geometry; synthetic geometry alone is not client qualification. If a later current-mode observation shows no verified pane/native primary, report that mode limitation rather than fixing a parser that was never reached. Historical cause remains unknown unless an actual failure-time boundary exists.

## Human CLI boundary: concrete proposal, not implementation authority

Current `commands/message.py:42–49` prints absolute target, transport and arbitrary adapter reason; common verbose is ignored here. `cli.py:102–108` prints internal error code/message for every GitHarnessError. `check.py:30–46` prints target/IDs/harness and reason; init/stop/sync/run-preview/config/worker outputs also have their own formatting. Native TUI streams and existing private diagnostic streams must remain outside a blanket text filter.

| Outcome | Proposed common human text | Exit/meaning retained |
| --- | --- | --- |
| accepted | Message submitted. |0; submission, not read/processing/completion |
| deferred | Not sent. Check the session input or open prompts, then try again. |3; definite pre-admission refusal; do not assert a prompt exists |
| uncertain | Submission could not be confirmed. Check the session before retrying. |5; never claim not sent or retry automatically |
| unavailable/offline | Session unavailable. Check that it is running. |3; do not launch/resume it automatically |
| unsupported | Messaging is not supported for this session. |4; no guessed alternate recipient |
| invalid input | Provide one message argument or stdin, not both. |2; precise corrective action |
| other failure | Operation failed. Use --verbose for details. |original code; retain specific safe recovery where known |

Use existing command/result/error boundaries to format a few typed statuses/codes, not regex rewriting of arbitrary adapter prose, a new logger or a broad message registry. Keep errors visible on stderr under --quiet; suppress accepted routine stdout there. Existing --verbose can expose target/transport/internal reason and actionable diagnosis without default payload logging. Unknown availability must remain distinct from confirmed offline; OpenCode's safe manual finish/interrupt recovery must not be reduced to a misleading generic success/retry message.

Existing structured JSON exists for check/sync only, not message. Preserve those fields/values and actual exit codes; do not silently invent message --json or alter hook/machine output. Keep deliberate run --print/explicit diagnostics useful; their path/argv detail is an explicit preview-contract question for the packet, not an implicit exception chosen by implementation. Foreground watcher/timer can keep useful event/count information while moving transport/registration diagnostics to verbose; no new model request or logging subsystem.

Contract amendment is necessary BEFORE implementation: current FEATURE-003 R4 mandates target+transport in default human delivery output; FEATURE-001 R2/init and R3/errors and FEATURE-002 check requirements also need a consistent human-versus-structured distinction where affected. Existing behavior is not a formatting bug against that contract. Manager owns the narrow owner-directed replacement and README proposal; no new questionnaire or automatic support reduction follows from this note.

Useful comparables: closed TASK-093(8) includes actionable reason propagation across CLI/check/launch but is substantially broader concurrency work, not a point proxy for presentation; TASK-083(3) covers broader thirteen-guide consistency/examples. Actual affected implementation estimates belong to the later bounded batch, not this research or elapsed effort.

Mind: recalled NORM-001 and native-oracle-contract (availableTrue/UNKNOWN is pending, not ready), native-binding-retention and native-exit-diagnostic-attribution via scoped semtools. The geometry/observation distinction is already covered by historical-layout limits; material current facts are captured here without a duplicate note, raw owner evidence or extra proof artifact. Stop bounded research at these supported findings and missing historical observation.
