# TASK-042 R1/R2 correction

Corrected source `f29c136ee31273016f0be6361f0eae16721a7c85`; [exact4paths](source-receipt.json).
This supersedes original submission2055dd67/09ad8223; original executor and
[reviewer evidence](../review-round1/review.md) remain unchanged.

R1: an unchanged Antigravity generation keeps the original presence/absence of
its optional executable observation in both view and serialized runtime authority.
Actual entry/path/PID/birth/cwd/home/target/generation checks still run. The next
and subsequent callbacks therefore retain a valid old v1 runtime ID and pass real
Core registration with the same label. No current descriptor is adopted, no old
receipt is upgraded, no missing path authority is fabricated and Core is unchanged.
Different native generations and actual-owner mismatches retain existing guards.

R2: Claude's client_version is an observational dataclass field, excluded from
parent-scope equality. Revalidation still compares every actual Binding identity
field and performs normal capture checks. Live refresh requires the same exact
process/runtime/SID/cwd and a validated captured history origin matching the native
home. It then retains that existing context verbatim, including its original
release observation. A release-only change is neither a scope conflict nor a
reason to rewrite the immutable receipt. Wrong or malformed origin still refuses
before descriptor mutation; owner and publication readback checks remain.

[Verification](verification.json): the original unchanged reviewer reproducer
passes **3/3**. Worker repeated-registration and release/origin controls are in the
full suite: **5113passed**, 18native deselected, 61warnings; combined90.93%, actual
branch85.6318% (85%floor).
[Full log](portable-macos.log), [JUnit](portable-junit.xml),
[coverage](portable-coverage.json), [CI summary](portable-summary.json).
Ruff passed. The earlier affected run179P is supplementary [focused evidence](focused.log).

[Rebuilt private wheel](wheel-source.json) has all111runtime/resource files
byte-matched to corrected source. All4 [installed config checks](installed-config.json)
passed dry-run/idempotence/user settings/hooks/MCP/AGENTS/installed invocation on
Darwin ARM, with zero native client invocations. Wheel SHA256 `f58cc5ebd7f61cdda874e2d578508298bb27a726a461f02e5f24589cf7e92e04`.
The existing private probe is [unchanged](../installed_config.py).

The final reviewer run explicitly uses pyproject.toml and the existing conftest
plugin because the reproducer lives outside works/tests. Earlier fixture/plugin/
unconfigured attempts are setup diagnostics, retained separately and not product
failures or final pass evidence. No test-framework or dependency change was made.

No native harness, owner configuration/history, hosted CI, push, publication or
paid inference was used. All latest native/fleet claims remain TASK-044. Root
LICENSE, other adapter source, original review and prior evidence are preserved.

The unmodified plugin-import setup diagnostic retains its blank EOF line; only
that raw file is excluded from metadata whitespace checks (hash in verification.json).
