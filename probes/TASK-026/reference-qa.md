# Native reference gate source QA — no Native

Frozen452inputs reference-manifest.json SHA256
b54544219f6e86d20bfa65232a36892080f2580e2cac92c623680fb2c488e149.
Proposed TWO sequential TUI processes in ONE capsule, Main<=2 total; see
reference-preparation.md. Original indexed scope is consumed and cannot apply.

87focused macOS and87Linux ARM tests PASS; source checks and isolated installed
controller import PASS. Includes product codecs/client/receipt/selection/Core
roundtrip and real WAL/raw+coherent reference retention/second prefix/credential
refusal tests. reference-linux.json verifies all452hashes, exact current wheel
installation offline/no-deps, Native absent/0executions, network none/no mounts/
ports and QA container removal/absence. Product source/package unchanged:
accepted corrected4e0c375d/548a086b artifacts/exact106source files are reused.
Ruff check/format pass for new sources and touched test fixture.

First preparation failed four integration tests when the mock native PID42 can
collide with the Linux test runner PID, selecting its fake callback instead of
the fake ancestor. Preserve reference-linux-first.json. Exact old fixture with
a simulated current PID42 reproduces the same ownership refusal and selects
callbackPID1000 (reference-fixture-collision.json). The fixture alone now chooses
os.getpid()+100000 for its stand-in ancestor; runtime behavior is unchanged.
Final87Linux pass. No product check was relaxed to accommodate the tests.

Reproduce from works/: `uv run --locked python
../probes/TASK-026/reference_prepare.py`. Preparation executes no Native binary.
After exact original review AND new finite manager binding only, use
reference_execute.py with required --reviewed-source COMMIT and
--manifest-sha256 SHA; it verifies the committed manifest/all inputs/native and
wheel pins/current installed product bytes, refuses existing reference-result/
and executes at most one capsule. New source needs explicit TWO-TUI finite
scope; old one-TUI conditional cannot authorize it. No publication or Native
support/full-task acceptance follows. Root owner LICENSE/AGENTS unchanged.

Preflight revision after9a959080: before closing the first Native writer, wait
for at least two completed persisted native rows and its actual matching native
summary row. This avoids testing a reference whose async save/index is incomplete;
no optional cache file is required. Projection/read failure still preserves the
checked known reference files after owned close before reporting failure; no
second TUI starts without completed reference persistence. Both87focused Mac/
Linux preparations and controller import rerun PASS/QA removed. The old
9a959080/fed18 conditional was explicitly NOT activated; original review and
manager binding must name this successor source and b5454421 manifest.
