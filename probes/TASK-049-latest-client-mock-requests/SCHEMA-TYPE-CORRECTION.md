# TASK-049 R1 exact JSON boolean correction

Reviewer identified that Python dictionary equality treats numeric0/0.0 as equal to False, so an unknown title schema additionalProperties0 was accepted as the known false schema. Manager authorized only an explicit False-type check and existing negative parameters in the same Claude fixture/unit home.

The helper now requires additionalProperties is False in addition to the existing complete known-format equality. Existing unit negative cases include0 and0.0 and verify refusal before admission; all knownvalid plain/JSON and Main isolation checks still pass. Focused39P/0failures/errors/skips0.18s; Ruff/format/whitespace passed. No generic validator, response renderer, Main/quota/runtime/dependency or workflow change.

Two-path snapshot `d165cf98606af7d6b67a23ac1c0415718804c06c3cd0d1600f7590dde5fb4c50` on base `095a7f56a6bca0b148ebb558827c3893eb9837db`. Earlier TASK049 actualNative3P and focused162 retain their exact scope; this guard affects only invalid schema numbers and leaves known valid reply bytes unchanged. Per manager/reviewer bounds no full suite, Native, build or29checks were repeated. TASK048 docs095a/wheel8a54/sdistef94 remain unchanged. Original R1 finding and prior evidence are preserved.

Exact two-source commit `38064e60085e2591973be25a72e6bf1a14b91094` on parent `095a7f56a6bca0b148ebb558827c3893eb9837db`; source receipt verifies all440Git/disk hashes, empty released index and preserved LICENSE. Task remains WORK pending independent R1/combined local readiness and final hosted gates. No owner state, host Native, CI/push/publication/install action.
