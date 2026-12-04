# CI39 R1/R2: applicable kernel tests and deterministic host fixture

TASK-016, developer/1. Source/focused correction only; current overall CI and
release acceptance remain open. Completed Linux3.12 job144851075424 at exact39e
had4718PASS/1FAIL/6SKIP/18deselected129.89s; original reviewer independently mapped
both findings29db9fc8. Six skipped cases come from five actual Darwin primitive
functions, one parameterized twice. No Native/client invocation in this work.

Five `skipif(sys.platform != darwin)` decorators become the standard pytest
`darwin_kernel` marker. A small collection hook explicitly deselects those items
only off Darwin, reports deselection, preserves all other item order/selection,
and does not alter existing collection/runtime skip-fatal hooks. Common functional
and simulated-platform tests remain on both OSes; required Native selection is
unchanged. Darwin executes the actual primitives and cannot pass a skipped one.
Three ordinary subprocess controls cover Linux selection, Darwin selection and
unexpected skip of an applicable Darwin-marked test. Native-marked fake item is
always excluded by the unchanged default selection.

The negative Channels host fixture previously patched platform=darwin but left
actual architecture. On Linux x86_64 and hosted Mac Intel that is now a valid
supported pair, so it reached a missing current-runtime.json. It passed locally
on Mac ARM by accident. Add ONLY machine=arm64 to make the intended unsupported
Darwin pair deterministic. The real runtime availability guard stays unchanged.

[Baseline Linux counter](linux-baseline.json): existing five files yield90PASS/
6SKIP/exit1; explicit Intel machine model for original negative fixture yields
one FAIL/FileNotFoundError. [Corrected counter](linux-corrected.json): kernel files
plus foundation controls101PASS/6deselected/0skip/exit0; Intel-modeled negative
fixture1PASS. This is ordinary Python in an existing Linux aarch64 image, network
none, no image build/provisioning/Native/inference. The driver exit0 alone is not
pass evidence; each recorded subprocess exit and summary is asserted. [Cleanup](linux-cleanup.json)
verifies normal stopped driver and owned container removal/absence.

Mac focused final group203PASS12.20s exercises actual Darwin primitives and common
oracles. [Verification](verification.json) and [six whole-source controls](source-controls.json)
show original test bodies, skip-fatal policy, Native fixtures/guards, product runtime,
workflows/pins/provider/protocol/wire/runner/deadlines/maps/specs/dependencies/lock
unchanged. Pyproject changes only marker registration; test policy docs explain
applicability. Full suite/build/hosted/Native replay is not performed; exact later
CI/release artifacts must contain and verify this source after original review.

Reproduce from works/ with uv:

```
uv run --locked pytest tests/unit/test_foundation.py tests/unit/test_process_file_capture.py tests/unit/test_claude_darwin_metadata.py tests/unit/test_claude_darwin_native_fixture.py tests/unit/test_codex_darwin_writer.py tests/unit/test_tmux_darwin_tty.py tests/unit/test_claude_channel_native_suite.py -o addopts='' -q
uv run --locked python ../probes/TASK-016/check_platform_selection_source.py
```

This patch addresses only confirmed R1/R2. Other completed Mac portable failures
and Linux Claude ordinary/import failures are separate pending evidence assessment;
full current CI was still running at source submission. No old failure is relabelled,
no guard/time budget/coverage exemption is added and no Release/retry is dispatched.
