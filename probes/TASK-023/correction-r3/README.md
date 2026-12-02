# TASK-023 R3 correction

Finding: ../review-round3/review.md at2570e52; exact prior productc9fedd3.
The shared require_current check now refuses missing enrollment when the
selected adapter declares activation ownership. Both worker creation and
delivery already call this check; neither may accept equal missing bindings.
There is no new protocol or consumer-specific authority layer.

Three ordinary regressions retain a live registered process, set native state
unknown and lose either activation/ledger into a legacy-shaped owner map, the
whole owner file, or the whole map. Check reports unknown; worker initialization
and publication are refused; delivery is uncertain without probe/send or native
verification, and descriptor/owner bytes remain unchanged. Existing nonoptional
legacy and explicit user-stop tests run in the full suite.

The unchanged reviewer reproduction now exits1 at worker creation with the
typed error "required activation binding is missing", rather than publishing a
worker and sending. Its finally block still terminates/reaps the child. The
regressions separately verify delivery refusal after the worker refusal; the
unchanged reproduction stops at its first refused operation.

Commands from works/:

```
uv run --locked python ../probes/TASK-023/review-round3/reproduce-action-downgrade.py
uv run --locked pytest tests/unit/test_activation.py tests/unit/test_workers.py tests/integration/test_message.py -q --no-cov
uv run --locked pytest -q --cov-report=json:../probes/TASK-023/correction-r3/coverage.json --junitxml=../probes/TASK-023/correction-r3/junit.xml
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py d87f5644b6f6529267c44810bf2019c545954fe7 /ABS/UNUSED_OUTPUT
uv run --locked python ../probes/TASK-023/correction-r3/verify-artifacts.py
```

An initial focused test command named nonexistent tests/unit/test_delivery.py
and collected no tests (exit4). The corrected command above uses the existing
integration/test_message.py and its complete passing log is focused.log.
Original review evidence is preserved unchanged. No native client, capability,
protocol, dependency/pin or current-spec change. This verifies only common local
behavior, not native support, hosted CI or release acceptance. Exact source,
image/driver/archive identity, test counts, coverage and package bytes are in
verification.json and linux/. The disposable Linux container has network none,
no mounts, cap-drop ALL, no-new-privileges and finite bounds.
