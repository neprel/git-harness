# TASK050 private hook observer must not change the observed outcome

Developer/1. Controlled/static diagnosis and minimum proposal only. Source44025f05/e71 remains unchanged. No Native, model, product API, subscriber, test-suite execution or owner action. This does not identify the actual macOS failure's operation, event, command, numeric exit or cause.

## Concrete existing invariant defect

`tests/native/codex/capsule.py` builds the observer inline after the unchanged installed GUARD. It first calls `_hook_exit = main()`, then imports/opens/locks/loads/seeks/dumps/truncates/closes the evidence file, with no observer exception boundary, then raises SystemExit(_hook_exit). Any ordinary exception in those diagnostic operations replaces the intended managed-command exit with an uncaught Python failure. Facts may already contain a real main0 when a later dump/truncate/close fails, or earlier callbacks may already have recorded0. Thus recorded main0 and a failed whole command can coexist; neither proves this occurred in Mac.

`observer-invariant-facts.json` executes the exact existing observer literal in an ordinary Python analysis process with controlled main returns0/5 and a synthetic Path.open error. Both runs call main once and raise ObserverOnlyError instead of reaching the requested SystemExit. No file is opened and no Native is executed. The first setup omitted the evidence environment and raised KeyError before open; `observer-invariant-first-setup-facts.json` is retained unchanged and explicitly excluded from the open-failure proof.

## Minimum observer correction proposed after manager freeze release

Keep `main()` **outside** the observer-only try. Wrap only the existing diagnostic imports/file update, including context-manager close, in `try/except Exception`; then raise SystemExit with the original return. Main's own return5 or exception/SystemExit remains unchanged. Do not wrap the installed GUARD, add authority checks, suppress signals/BaseException or catch a main exception as observer failure.

```python
_hook_exit = main()
try:
    # Existing imports and same locked existing-file update, including close.
    ...
except Exception:
    pass
raise SystemExit(_hook_exit)
```

This is an instrumentation boundary, not product success-on-error. It must never fabricate a completed_hook_events entry on diagnostic failure. The original controller first-turn actual SessionStart0 assertion, capsule actual Start0/End0 assertion, exact Native marker rejection and every lifecycle/history/cleanup assertion remain mandatory. Missing/corrupt evidence still fails those existing checks; no failed case is promoted from an absent observation. Prior genuine sticky nonzero codes remain sticky.

After all existing public config-preservation assertions have passed, initialize the same `executed-hooks.json` with only `{"completed_hook_events": {}}`, instead of copying the complete merged hook commands into it. The real merged hooks.json/config remains unchanged. This keeps the existing key/path/readers and positive predicates, while each callback updates a small event map rather than repeatedly serializing installed Python commands. No new file, runtime schema/service, receipt protocol or diagnostic flag.

## Closed Native UI fact, without invented attribution

In the same existing finish diagnostic block, a future approved patch can recognize the exact Native system-error phrase `hook exited with code N` in the already captured controlled TTY region. Export a numeric code only when the observed code is unambiguous and bounded; unknown/multiple different codes remain null. Export only a recognized finite system-error reason/header category, not raw text, paths, command contents or conversation data. The current generic Hook failed header does not contain event or handler identity: those fields must stay unknown unless the actual captured header explicitly supplies them. Do not assign managed versus /bin/true from main0, timing or config order. Existing marker rejection remains failed regardless of exported codes.

This UI extraction is a bounded extra fact, **not a promise of whole-command event/handler attribution**. The observer correction likewise removes a demonstrated measurement defect without proving that it explains the observed Mac error. No new subscriber/wrapper is part of this proposal.

## Exact proposed scope and validation

1. `works/tests/native/codex/capsule.py`: observer-only exception boundary and compact existing evidence initialization after config assertions.
2. `works/tests/native/codex/controller.py`: exact closed Native UI code/reason/header extraction in the existing failure capture, preserving unknown identity and all predicates.
3. `works/tests/unit/test_codex_progress.py`: execute the real generated observer literal with representative open/lock/load/dump/truncate/close failures, main0/main5/main exception, compact normal sticky facts; verify safe UI facts and the unchanged marker refusal through existing report projection. No Cartesian matrix or new test framework.

After explicit authorization/release: only the existing Codex progress unit home plus focused Ruff/format/whitespace, freeze exact delta for narrow independent review. No Native/CI repeat until manager separately chooses it. Accepted Antigravity read-only pre-reap is a separate deferred one-path change and is not silently bundled here. All original failed and successful packets remain source-qualified and unchanged. Root LICENSE and owner state remain preserved.
