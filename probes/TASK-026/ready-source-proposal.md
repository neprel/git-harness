# Minimal corrected model/setup proposal — source only

No Native execution or replay. Preserve7cf8238/ecb5f79 and all three earlier
inspection bundles. The actual rejected path does not justify a wildcard model
route, alternate URI guess, binary patch or positive response to an unknown role.

## Normal model instead of custom URI

Use only normal `modelProvider: "gemini"`, generated dummy GEMINI_API_KEY and the
documented local GOOGLE_GEMINI_BASE_URL. Drop customModelsConfig entirely.
Propose normal selector `--model gemini-3.8-flash-low`: the exact selector occurs
in our pinned binary at byte108638810, and current official
[model documentation](https://antigravity.google/docs/models/) and
[vendor article](https://antigravity.google/blog/gemini-3-8-flash-in-google-antigravity)
still describe Gemini3.8 Flash and its reasoning levels. This is a declared test
selection, not a change to user preferences or an unannounced fallback.

The official URI schema and observed1.5.20 path are not sufficient to establish
correct custom-URI parsing. An older1.3.5 issue example uses a different form;
it is not authority to patch the current binary or broaden import support.
Resolving that unrelated parser ambiguity is unnecessary for a normal-model
integration test. Main's exact normal REST model route still needs current-native
confirmation; unknown routes remain refused and recorded.

## Known auxiliary path: negative response and classification only

The exact observed gemini-3.1-flash-lite-preview model path is known; its purpose
is not. The binary contains that literal and both warmup/title code, which does
not associate this request with either role. Do not assert title or warmup.

Propose at most one explicitly known negative response to this exact auxiliary
path, with generated dummy auth and bounded JSON input. Preserve method/path,
query-key set, size/hash, JSON key/role/part structure, and whether exact synthetic
seed/reply occurs. Export no raw text/body/auth. Classify only non-seed versus
seed-bearing native auxiliary request; retain unknown purpose. Return a fixed
error, **no model reply**; this known negative does not stop unrelated Main by
itself. A duplicate or any other unknown request aborts. No positive auxiliary
mock or purpose claim is proposed without further evidence.

## Normal composer before seed

Launch one ordinary TUI without --prompt-interactive. Retain normal recognized
first-use consent and redacted current-frame diagnostics. Require the explicit
normal model header, absence of setup/auth/approval, one empty current composer
row at the actual output cursor, actual parent birth and active bracketed-paste
mode. Missing/unrecognized readiness means no seed and an unknown result.
Do not require SessionStart before user input: documentation only places it
before the model invocation.

Then paste exactly one bracketed synthetic seed, verify literal current input
and cursor, and send a separate Enter once. No retry/blind timed Enter. Keep one
strict Main reply, optional read-only get-metadata only from verified live native
hook context, the same history/privacy guards and all isolation/output/cleanup
bounds. No sender body, port guess, account, headless replacement, new service,
configuration bypass or positive unknown-model response.

This is the source proposal for a concrete corrected fixture/controller and its
portable checks. Exact original-reviewer preflight and manager finite scope are
required before a fresh Native result; no current execution authority is inferred.
