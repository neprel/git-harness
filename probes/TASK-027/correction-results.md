# TASK-027 P1/P2 source correction

Product `837f819`, developer/1, 2026-11-30. Returns source component to original
reviewer/1 after findings `b4b2008`; not native support or whole-task acceptance.

P1: every initialize/ping/error/channel write now uses Wire.emit, which clears
readiness and records failure on output error. Output also latches failure while
holding its existing serialization lock. A queued writer checks that latch after
acquisition, before writing. No additional stream/lock framework. The new real
pipe/event-barrier regression holds a partial ping write, queues a channel writer
on the existing lock, then releases the failed response. Both operations fail;
the pipe contains exactly the initialization reply and partial ping bytes, with
no third frame. Both original reviewer regressions now pass.

P2: native selection is recognized only in an unambiguous option prefix. Leading
separate/equals development-channel forms still work, as do forms after a UUID
`--session-id`, `--resume` or `-r`. Other prefixes, required-option values,
positional prompt text, `--` and malformed/missing UUID values refuse selection.
This deliberately avoids recreating the entire native CLI parser. Configuration
guidance and the requirement map state the supported ordinary invocation with
channel selection first. Unknown prefixes are not guessed as enabled; broader
native option compatibility remains unclaimed.

| Check | Result | Evidence |
| --- | --- | --- |
| Focused new component/config plus original reviewer regressions |78pass |[focused](correction-focused.log) |
| Full macOS Python3.13 portable |2724pass;9native excluded;4 retained forkpty deprecation warnings |[full](correction-full.log) |
| Actual branch coverage |3827/4490=85.23385300668151% |[JSON](correction-coverage.json) |
| Ruff |check/format pass241files |[lint](correction-lint.log) |
| Distribution verifier |29checks pass |[distribution](correction-package/distribution.log) |
| Clean installed-wheel regression cohort |190pass;8 unregistered unit-marker warnings under isolated `-c /dev/null` |[wheel](correction-package/clean-wheel-2.log) |
| Runtime source/wheel/sdist bytes |95exact files |[manifest/artifact hashes](correction-package/package-report.json) |
| Requirement map |scripts/report_ci.py --requirements passes |works/docs/testing.md |

Reproduce from `works/`:

```sh
uv run pytest tests/unit/test_claude_channel.py tests/unit/test_claude_configuration.py ../probes/TASK-027/product-review/test_counterexamples.py --no-cov -o addopts='' -q
uv run pytest
uv run coverage json -o ../probes/TASK-027/reproduced-correction-coverage.json
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
```

Build outputs are separate at `works/dist/task027-correction/`; the unchanged
distribution verifier and clean installed environment are reproduced by
[correction-package-check.py](correction-package-check.py), with a fresh output
directory for any replay. All prior failed source/probe/coverage evidence remains.

No Claude/native SDK/model/account execution or changes. Root owner AGENTS.md and
LICENSE excluded. No new module/dependency/common API/schema, capabilities or
history codec changes. Optional owned-run automatic opt-in stays deferred, with
legacy argv/fallback unchanged. Direct lifecycle/SessionEnd ordering, actual
eligibility/delivery/busy behavior and persisted isMeta remain unproved. Original
reviewer exact-source assessment precedes any separate native preflight/scope.
