# TASK-024 R1 launcher recognition correction

Independent findingb5a532e is confirmed. Program recognition no longer searches
through arbitrary launcher arguments. It accepts the actual git-harness program
or a Python/PyPy interpreter's script/module/managed-code operand, retaining
ordinary interpreter options. uv/uvx parents and python -m uv are excluded.
No cleanup/owner/proof/signal rules or CLI interfaces changed.

The unchanged reviewer reproduction now records distinct real uv/worker PIDs,
GC exit0, cleaned1/skipped0/failed0 and no remaining worker records. The owning
simulated harness process remains intact. Its original failure stays in ../review/.

Regression starts real `uv run /PATH/git-harness timer --target FILE` in an
isolated root. The executable uses a real inert WorkerSpec context/lease/record,
matching the existing smoke; the actual stop CLI must clean the worker and leave
no bogus unknown launcher. The test controls uv through inherited UV_PYTHON and
offline configuration, preserving the normal parent argv shape that failed.
Initial fixture invocation supplied options before the operand and could not
find Python in its isolated PATH; it was corrected to the fixed interpreter
and ordinary argv before verified results. Three launcher argument cases and
all existing Python flags, managed invocation and actual missing-worker-record
unknown tests remain exercised. No native client, inference or new framework.

Commands from works/:

```
uv run --locked python ../probes/TASK-024/review/reproduce-uv-launcher.py
uv run --locked pytest tests/unit/test_worker_gc.py tests/unit/test_workers.py tests/unit/test_cli.py -q --no-cov
uv run --locked pytest -q --cov-report=json:../probes/TASK-024/correction-r1/coverage.json --junitxml=../probes/TASK-024/correction-r1/junit.xml
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py f8d9be81d79f9757802989b8dcd2e0565a2bcd61 /ABS/UNUSED_OUTPUT
uv run --locked python ../probes/TASK-024/correction-r1/verify-artifacts.py f8d9be81d79f9757802989b8dcd2e0565a2bcd61
```

Linux evidence retains exact product archive/image/driver/runtime/commands and
container removal. Network none/no mounts/cap-drop ALL/no-new-privileges/finite
bounds unchanged. No native, hosted or release acceptance claim. Earlier task
and review evidence is preserved; root owner LICENSE remains untouched.
TASK-013 updated unverified source drafts were checkpointed separately6c9be08
outside works/ before this correction; no native run occurred.
