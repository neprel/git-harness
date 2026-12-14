# TASK050 code127 provenance and remaining capture gap

Developer/1 SOURCE/retained-only. Source47fbe6cb/canonical4401731b2f8 unchanged; no product edit, test suite, Native/model/CI/index/owner action. Current CI49143282991 is HOSTED BLOCKED. Facts and executed in-memory collector/parser controls: CODE127-CONTROLLED-FACTS.json. The generated program was built as text with controlled placeholder paths and never executed; it is not claimed to reproduce missing Mac command bytes.

## Four configured commands, not four observed whole-command exits

Frozen capsule.py223-292 writes/asserts this inventory before the failing controller:

| Event | Entry | Command | Timeout |
|---|---|---|---|
| SessionStart | preserved fixture user | /bin/true | 3s |
| SessionStart | managed | exec ABS_INSTALLED_PYTHON -I -B -c MARKER+GUARD+registration-main+private-observer VERSION ABS_PACKAGE_ORIGIN DIGEST | 15s |
| SessionEnd | preserved fixture user | /bin/true | 3s |
| SessionEnd | managed | same generated command shape with event-specific observer key | 3s |

configuration.helper_invocation replaces only the GUARD CLI dispatch with registration.main; shlex preserves the program as one argument. The fixture then replaces the final SystemExit(main()) with main() followed by diagnostic-only locked file update and SystemExit(original return). The installed GUARD and registration code remain in the same Python process; no extra shell subprocess or observer wrapper is added by this instrumentation. The Native engine itself runs configured commands through its shell. Controlled generation verifies quoting round-trip and none of the three marker literals in the composed program. Actual Mac absolute Python/package paths, full generated hooks.json and the failing shell command are not retained in the public report; no path availability or exec success is inferred from source alone.

executed-hooks.json starts empty after config assertions. Each successful diagnostic update stores event -> (old nonzero or returned main code). A recorded nonzero is sticky; zeros neither count nor identify invocations. The current Start/End0 fields prove recorded instrumented main completions returned0. They do not cover /bin/true, shell launch/exec, unobserved or interrupted invocations, or whole-command final status. Diagnostic IO Exception is swallowed transparently, while main remains outside that handler; it does not force success or grant callback authority.

## What127 actually means in this packet

controller.finish extracts a unique numeric token at most255 from the entire CSI-stripped lowercase transcript using its existing exit-text regex. Reason1 means recognized exit-code text, not errno1 or an operating-system cause. It neither requires a Native header nor binds the match to the header/context/candidate later chosen by hook_error_text. Actual exported facts are127/reason1 and fixed unattributed-runtime fallback; raw matched text and authenticated command status are unavailable.

Actual AST controls demonstrate identical failed/exit/refused marker flags and127/reason1 for a complete feedback-shaped block, a quoted ordinary string and erase-joined text. The current controlled command program contains no such literal, so copied generated-command source is not established as the match; other copied/help/ordinary UI text remains unproved and not excluded. Neither a real shell failure nor a false positive is established for Mac.

Exact rust-v0.177.4 [command_runner](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/hooks/src/engine/command_runner.rs) returns no numeric exit code on shell-process spawn error; successful wait copies the child status code. It builds the selected shell, or SHELL/default /bin/sh with -lc, around the configured command. Thus a genuine Native nonzero-status report could describe a shell/exec failure or a child returning127; it does not uniquely prove missing executable. Failure before shell spawn follows a different source path. These are source possibilities, not an attribution of the observed regex token.

Exact [SessionStart parser](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/hooks/src/events/session_start.rs)316-321 emits only generic numeric exit text for nonzero status, ignoring stderr in that branch. Exact [SessionEnd parser](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/hooks/src/events/session_end.rs)110-115 instead uses nonempty stderr and falls back to numeric text. Even recovering a complete Start error cell might yield only127, not an underlying shell error. This does not identify the current event.

## Definite remaining collector gap and smallest proposal

Current bounded CSI C normalization applies only inside verified detail. A header drawn as bullet + CSI1C + Hook failed fails the header regex, since CSI is retained there rather than treated as whitespace. The actual collector then discards an adjacent useful SYSTEM reason, producing exactly the current unattributed fallback. Default CSI C has the same demonstrated effect. Numeric parser still emits127/reason1. With plain header, the same useful error/errno/reason survives and token is redacted; the shared sanitizer is not the cause of that controlled loss. This is proof for supplied strings only; the missing Mac header could have another format or no actual header.

Smallest supported correction proposal: in existing hook_error_text only, permit the same bounded forward-C padding specifically in the structural gap between an already matched bullet and literal failure-header words on one row. Preserve other-motion/erase boundaries and ordinary quoted/unverified fallback; do not generally strip controls or add a renderer. Existing progress-home controls should execute the collector and exporter for bullet-C/header detail, useful error/errno/privacy/bounds, quoted/erase negatives and existing candidate selection. Keep numeric fields explicitly text-derived, all original marker/StartEnd0/functional assertions, drain and H1/H2 unchanged. No command, receipt-authority, timeout, runtime/schema/subscriber or new diagnostic machinery change is justified. Manager authorization and same-reviewer narrow readiness are required before implementation/hosted sequencing.

Do not label the prior CSI correction an actual Mac-cause fix, infer the incomplete Antigravity/cycle case, change /bin/true, or promote main0 to whole-command0. Current cause/command/event/handler remain UNKNOWN. Upstream bytes are preserved unchanged as code127-upstream-*; two exploratory engine/session_start.rs and engine/session_end.rs fetch paths returned404 before their real events/ paths were located. No absence conclusion follows from those failed paths.
