# Corrected linked-tool QA — developer/1

Product `7d85f49f`; independent source acceptance `15becbc6` closes D1.
Frozen inputs: `tools-fixed-qa-manifest.json` (504 files), SHA256
`22f5cde7a35b9ae5c32a2fc6a07b4b205a9f0e6023680da82ed5e75feae52593`.

- macOS: 3079 passed,12 deselected,89.83%,94.68s (`tools-fixed-macos.log`).
- Linux ARM: installed wheel,3079 passed,12 deselected,90.00%,115.03s;
  CONFIGURE-only metadata, controller import and nine public config calls across
  three layouts pass, Native binary absent (`tools-fixed-linux.json`).
- Exact109 wheel/sdist source files, extracted-wheel import and unchanged public
  capability metadata pass (`tools-fixed-package.json`).
- Distribution:29 checks pass (`tools-fixed-distribution.log`). Temporary copied
  diagnostic assertion includes stdout and stderr; product verifier unchanged.
- Linux container removal and subsequent absence verified. Native executions:0.

Wheel in `/tmp/task026-tools-fixed-dist/` SHA256
`c1d902c065c3a029f6f06f732ae16497b125068bd2c010b4d20bb688e5e5f0de`;
sdist `21f9953b3453035e6b4a3e6c454a583571ebcb5f3d38181c47b4aba2982b241b`.
Reproduction: from works, helpers `tools_fixed_package.py`,
`tools_fixed_prepare.py`, `tools_fixed_distribution.py`; frozen source bytes
must match. Previous rejected2151 QA remains in tools-initial-qa-results.md.
No actual Native tool continuation, images, compatible compaction or full TASK026
acceptance is claimed. New Native fixture work is outside this frozen snapshot.


## Independent QA acceptance — reviewer/1, 2026-12-01

298b280c QA accepted for source7d85f49f only. All504 immutable inputs and exact
22f5cde7 manifest SHA match committed bytes. Wheelc1d902 and sdist21f9953 hashes
verify; all109 packaged Python/TS files independently equal committed product
bytes in BOTH artifacts. Retained Mac3079/89.83%94.68s, Linux3079/90.00%115.03s,
29 distribution checks and Linux removal reports checked; actual QA container
absence independently confirmed. Distribution helper changes only diagnostic
assertion output in a temporary snapshot, preserving verification conditions.
Independent3079 full source check remains15becbc6. No Native execution or tool-
context continuation acceptance. New product WIP is outside this checkpoint.
[Independent evidence](review-tools-qa-cases.json).
