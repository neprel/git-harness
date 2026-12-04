# TASK-016 R1/R2 independent source review

Reviewer/1 accepts the narrow correction at exact51cfa94fe65944b0104d8a27ed62d52458ef03a1.
This closes the previously recorded R1/R2 source findings, not TASK-016 or the
failed39e CI. [Verification](platform-selection-independent-review.json).

An immutable Git archive and fresh external locked/copy environment passed all203
focused macOS tests in12.94s, including actual Darwin primitive tests and three
subprocess selection/skip-failure controls. The same frozen seven-file group in
existing Linux image, network none and explicit shell entrypoint, passed197 with
six deliberate deselections in22.33s. No skipped tests or Native client commands.
The read-only snapshot was tested with exact-source PYTHONPATH and existing
ordinary Python/pytest environment using uv --locked --no-sync; container exited0
and --rm removed it. This is a focused ordinary test run, not Native evidence.

Six whole-source AST/TOML/scope comparisons independently rerun against exact
baseline39e and exactsubmitted51cfa94f verify only the five decorators, unused sys
imports, explicit collection deselection hook, one deterministic unsupported host
pair, three new controls, marker registration and policy docs. Runtime, Native
fixtures/guard, workflows/pins/deadlines, dependencies/lock and current specs are
unchanged. Existing runtime/collection skips still fail; applicable Darwin cases
execute. Ruff on all eight changed Python files passes.

The hook partitions collection in existing order and reports deliberate
inapplicability through pytest_deselected. Common simulated-platform tests remain
selected. The fixture explicitly uses Darwin/arm64 rather than relying on the
review host architecture. No production Mac Intel support is removed.

Reproduce the focused command from the executor README in a frozen51cfa94f works/
with a locked environment; compare ASTs against39e. The executor source-control
script needs Git BASE access: reviewer supplied the actual repository for read-only
Git comparisons while retaining frozen snapshot product reads and fixed end SHA.
Prior rejected CI remains recorded. R3/R4 and actual Claude failures need their
own scoped correction/verification; no release gate or build-only artifact pass.
