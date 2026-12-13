# TASK050 marker provenance and actual Native error capture

Developer/1. SOURCE/RETAINED-only proposal. Source159/b8 unchanged; no test suite, Native/model probe, source edit or new process/subscriber. Current hosted blocker is a **substring assertion failure**, not established whole-command failure, handler/event attribution or nonzero exit.

## Concrete facts

- Current GUARD, generated observer and composed managed-hook program contain none of the three marker literals. The unrelated controlled command is /bin/true. Config notes also do not contain hook failed. See hook-marker-source-retained-facts.json.
- Four available retained private0.177.4 **older passing Linux** TTYs have zero raw or existing-CSI-stripped marker occurrences. The new-a sample includes normal /hooks review. A fifth requested filename was absent; no missing sample was invented. Current159 runner privateTTY was removed by its existing TemporaryDirectory. The failing Mac packet has no rawTTY. Therefore copied command/details false positive is not proved or ruled out for Mac.
- The current scanner examines the entire transcript, including browser/review output, and removes every CSI sequence. Static counterexamples show that ordinary quoted command text matches, and deletion of an erase-line sequence can join erased text into hook failed. These demonstrate an overbroad predicate in principle, not the actual Mac occurrence.
- Exact tested-release [HookCell source](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/tui/src/history_cell/hook_cell.rs), lines254-325, renders a Failed run as a bullet plus Hook failed header, followed by output entries, typically with an indented branch marker. It does not render event/handler identity. This gives a positive system-feedback shape to capture, distinct from an arbitrary substring. The full upstream /hooks help implementation was not exhaustively resolved; no unsupported UI-help claim is made.

## Concrete minimum proposal: three existing paths, one text field

1. **tests/native/codex/controller.py**: immediately before the SAME current three-marker assertion, locate the matching span and capture only a verified Native feedback header plus its adjacent indented detail lines. Bound to at most8lines/2048UTF-8 bytes; annotate truncation. Remove OSC payloads/SGR styling, preserve cursor/erase transitions as boundaries instead of joining text across them. Recognize the Native bullet/header and branch/indent detail shape; ordinary quoted command/help/chat text is not promoted to Native feedback. Record the known hook-browser interval locally, so an unattributed match can be described as browser/runtime context without exporting that ordinary text or inferring cause.

   Put the sanitized block in a single existing-controller field `hook_error`. If no verified Native block is available, its safe content states only unattributed marker/context; it must not claim a Native failure, event or handler. Native event/handler remain unknown unless actual Native text explicitly identifies them. Keep all original marker, actual Start/End0, lifecycle/history/cleanup assertions unchanged until evidence establishes a separate correction.

2. **tests/support/native_isolation.py**: extend the existing record_failure per-case text pattern with exactly one Codex-only `hook_error` string in the SAME native-failure.json/final report. Validate type, byte/line limits, allowed feedback/context preamble and absence of unsafe control/credential patterns. Do not overload `error_line`: that existing field is a numeric Python source location, not an error-text channel. No new artifact path, service, subscriber, dependency or general failure framework.

3. **tests/unit/test_codex_progress.py**: existing-home controls execute actual capture/projection. Positive full Native header/details retain the error reason. Negative quoted-command/help and CSI-joined cases remain unattributed; prior marker assertion still fails. Verify multi-line/wrapped details, bounds and privacy, original main0 facts, unknown identity and failure projection.

## Sanitation must retain the reason

Redact only exact known controlled-fixture credential values, explicit authorization/bearer/API-key/token/password value patterns, credential-bearing URI components, and known fixture HOME/WORK/target paths. Keep error class, errno/status numbers, operation names and non-sensitive explanatory words. Replace any embedded hook-input/response JSON fragment with a payload-omitted marker while retaining the surrounding system-error explanation. No arbitrary whole-line replacement merely because the reason is unrecognized. No environment dump, rawTTY, command source, conversation/provider body or owner data is exported. Shared projection revalidates the single bounded sanitized value; tests include credentials and paths adjacent to the useful reason.

This produces the actual system detail when present and an explicit provenance limit otherwise, rather than another ambiguous failure Boolean. It does not claim that the current Mac marker is false or that observer IO/stdin caused it. After authorization: targeted existing Codex progress/privacy projection controls plus focused lint, freeze and narrow review. Any next Native/Mac run requires manager sequencing after review. Source159 remains frozen pending that decision; terminal61 evidence packet and prior packets stay unchanged.

## Addendum: ready-only PTY tail before classification

Manager's additional source hint is confirmed: pump reads at most one65536-byte chunk and then samples waitpid; finish stops pumping as soon as status becomes non-null. No later post-exit read exists before classification or the finally transcript export. `postexit-drain-controlled-facts.json` executes the actual current pump/finish-prefix AST with controlled in-memory IO: first /quit echo, then Native header plus verified exit0, while a detail chunk is already ready. Original marker assertion still fails, but the detail is absent and one ready chunk remains. This is a demonstrated collector gap, **not proof of what happened on Mac**.

Minimum addition in the SAME controller.py scope: after the existing verified waitpid exit/status assignment and before close-warning/hook classification, drain only ready bytes using the existing select/read/EIO mechanism:

```python
while select.select([self.master], [], [], 0)[0]:
    try:
        chunk = os.read(self.master, 65536)
    except OSError as error:
        if error.errno == errno.EIO:
            break
        raise
    if not chunk:
        break
    self.transcript.extend(chunk)
```

No blocking wait, sleep, deadline, process, Native query/input or new artifact. Do not call the full pump after exit: it includes0.02s select and trust/terminal-query input paths. The compact tail loop reuses its read/EIO handling without those side effects. The controlled model retains the previously lost detail with select timeout0/no extra input, and separate empty/EIO models stop after one read. Future existing-home controls must cover non-ready, EOF, EIO, split header/detail and unchanged quit+separate Enter/marker rejection. Exact three-file proposal bounds are unchanged. Source159 remains untouched until manager grant.
