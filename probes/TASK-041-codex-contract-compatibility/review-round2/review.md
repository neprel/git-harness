# TASK-041 independent acceptance, round 2

Reviewer/1, thread `01a220e2-cf30-7a21-bd3d-cc2b16bdf087`.
Source `bc11fae946c0ea59877ffda86c4cd617bbb42009`;
submission `81ddd6fdf97b7bda75dd70bba915d688e289b350`.
Approved CHANGE-012 `6180aaa78cae2ad2b0135ff204ce4529492b7a07`.

Verdict: **accept TASK-041; R1 closed**. No remaining blocking findings in the
assigned Codex correction. Manager retains final task closure authority.

## R1 verification

The exact correction changes only embedded registration/probe and their two
existing test modules. `entry_matches` uses OS same-file identity between the
actual process executable and the native argv entry. Absolute and relative
aliases work; bare entries resolve through the actual process's captured PATH,
with relative PATH components interpreted from its cwd. Missing process PATH
cannot use the observer's environment. Registration rechecks the entry after
metadata inspection; private capture retains its repeated snapshots/checks.
No fixed hash, app-release, CPU allowlist or wrapper-launch mechanism was added.

Copied the [original round-1 reproducer](../review-round1/repro_executable_identity.py)
unchanged into the frozen candidate. Both formerly failing refusal controls now
pass: contradictory executable/entry facts cannot publish a registration or
produce an OwnedSnapshot. Prior finding and evidence remain unchanged.

## All four task criteria

| Criterion | Result |
| --- | --- |
| Remove artificial platform/build/release vetoes while preserving identity/contracts | Original removal remains; R1 restores actual entry binding in both embedded paths. The owned-server binding remains unchanged. |
| Private installed-wheel ARM configuration and own invocation | Independently rebuilt identical corrected wheel; dry-run, idempotence, user settings/hooks/AGENTS, isolated installed origin and installed invocation pass with zero native calls. |
| Changed releases/builds work; wrong identity/contracts and internal history protections refuse | Independent **654 tests pass in 6.46s**: all 652 Codex tests plus the unchanged original two reviewer controls. Alias positives, observer-PATH refusal, changed-release/build positives and existing peer/SID/contract/cursor/prefix/callback/admission controls pass. |
| Observed metadata, exact source and limitations | Fresh origins/imports retain actual release or unknown, existing opaque receipts remain byte-identical, stable internal codec/schema/prefix checks remain. These paths are unchanged by the four-file correction. |

Frozen submission extracted outside the shared checkout. Compared all **434 tracked
works files** byte-for-byte with the corrected Git source, then verified all four
submitted correction hashes. TASK-043 WIP was not part of the snapshot. The extra
diagnostic test is reviewer-only and is not a product change. No broad portable
suite replay was needed after these focused passes; developer's 5042 portable
results remain inspected executor evidence, not reviewer-run results.

[Verification manifest](verification.json), [654 testcase records](tests.xml),
[focused final output](focused-final-output.log), and independent
[installed-wheel receipt](installed-config.json). Rebuilt wheel SHA256:
`4fc3c0bc1b93c5406dae5007113a1fe86c71fc3142c56be67651b3ed39da200b`,
matching the submitted corrected wheel.

This accepts the assigned Codex implementation and private configuration scope,
not latest-native compatibility or managed-fleet readiness. TASK-044 retains
isolated latest-native/integration acceptance. No native client, paid inference,
owner configuration/session/history/trigger change, publication, push, Git staging
or commit was performed. No shared product code or peer WIP was edited. LICENSE
remains SHA256 `fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`.
