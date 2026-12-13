# TASK050 bounded hook-error capture local review

Reviewer/1 verdict: **CHANGES REQUESTED**. Exact canonical440 `1d260b71af861ae15fd6e9b396e33afb194d7fe4a7123eb1723f2d9af4c6f038`, basecf9eeda026f3f0efb6800d67660a4d64d227904e. Scope only controller.py, native_isolation.py and test_codex_progress.py. Task WORK; no formal transition.

## Blocking findings

**H1 — Embedded payload fragments are exported.** `works/tests/support/native_isolation.py:81` removes only a complete brace-delimited object. An incomplete object (`InvalidJsonError errno22 response {"body":"PRIVATE_PAYLOAD_FRAGMENT"`) and a JSON array (`InvalidJsonError errno22 response ["PRIVATE_ARRAY_BODY"]`) remain in the accepted feedback detail. Actual hook_error_text, actual record_failure and persisted native-failure.json all retain the synthetic body values. This violates the approved requirement to omit any embedded hook-input/response JSON fragment and avoid provider/conversation body export. Malformed JSON is directly relevant to the diagnostic channel's purpose. Remove the body/fragment while retaining the safe error name, errno and surrounding useful explanation; retain the existing byte/line bounds and revalidation. No new general failure framework is needed.

**H2 — Quoted credentials with spaces are only partially hidden.** `works/tests/support/native_isolation.py:72` uses a whitespace-delimited value pattern. For `AuthError errno13 password="PRIVATE PASSWORD TAIL"`, the actual collector/exporter persists `password=[credential omitted] PASSWORD TAIL"`. A credential suffix is still exposed. Omit the complete quoted assigned value, including spaces, and keep the safe explanation and sentinel idempotent through shared revalidation. Exact environment fixture-secret replacement does not cover this separate explicit credential-assignment rule.

These are concrete controlled export defects, not hypothetical authorization requirements or historical Mac-cause claims. Evidence: [actual-path counterexamples](hook-error-privacy-counterexamples.json). All values are synthetic. A first reviewer probe looked for native-failure.json below output rather than its documented parent and stopped after the first call; corrected probe read the actual parent path and verified all three persisted outputs. No Native/model or test suite was invoked.

## Verified unaffected scope

All440 disk hashes and canonical encoding verified, exactly3 base-delta files/frozen patch match; other437 including runtime unchanged. Index empty/LICENSE preserved. Nine new safe hashes plus all291 prior entries across10 immutable packets match. Corrected XML150 tests (99progress+51isolation),0failures/errors/skips; initial4failed/146passed XML remains intact. Existing lint/format/whitespace receipts inspected. Passing controls do not cover H1/H2.

Ready-only postexit drain uses select timeout0 and existing EOF/EIO handling, no full pump, wait, postexit input, process, subscriber or deadline. Original quit/separate Enter, exact three-marker assertion and mandatory actual StartEnd0/lifecycle/history/ownership/cleanup predicates remain. Browser interval and unattributed fixed fallback avoid event/handler attribution. A feedback-shaped block is structural evidence, not proof of authenticity or historical Mac cause. The bounded one-field shared export remains within approved scope; no preference-based redesign requested.

Correction should stay in the approved sanitizer/current existing unit home, retain useful SYSTEM reason/idempotence/limits, and add focused controls for these specific failing forms. No broader tests/Native/CI/publication justified by these local findings. Earlier source qualifications, hosted BLOCKED decisions and findings remain intact. Actual Mac cause UNKNOWN; no formal acceptance or transition. No reviewer product edits, source/index/CI/owner/publication action.

[Verification](hook-error-local-verification.json); upstream [results](../HOOK-ERROR-RESULTS.md), [patch](../hook-error-source.patch), [checks](../hook-error-checks.json). Outbound native unavailable: persisted verdict/final reply use the authorized developer relay.
