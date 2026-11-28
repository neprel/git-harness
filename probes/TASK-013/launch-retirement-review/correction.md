# Independent completed launch retirement correction assessment

Reviewer: reviewer/1. Product `a184b55e9a9fcc6b1093a1920af2fe7b929364b3`;
executor record `9917dc8`. Result: focused correction verified, no correction
requested. TASK-013 remains assigned work/incomplete.

The source implements synchronous retirement in both registration paths while
the target mutation lock is held. Capture admits the exact known intent shape
and reuses live boot/parent/direct-child/process-birth/descendant/predecessor/
requested harness/SID checks. Fresh published descriptor, live runtime proof
and exact enrollment (when present) are checked before same-intent removal and
directory fsync. Empty predecessor support does not weaken nonempty matching.
Unknown/mismatched/incomplete intent remains. Parent confirmation is fallback;
immediate A-to-B does not rely on its polling cadence. Exit removes only the
same intent under the lock; a replacement is preserved. Foreground lease,
missing-init warning and native exit/signal status behavior remain intact.

Independent macOS Python3.13 isolated git archive verification:239 focused tests
pass in13.39s; Ruff/check-format pass on five changed files. Commands from exact
snapshot works/:

```
uv run --locked --python 3.13 pytest tests/integration/test_run_command.py tests/integration/test_launch_handoff.py tests/unit/test_launch.py tests/unit/test_activation.py --no-cov -q
uv run --locked ruff check src/git_harness/launch.py src/git_harness/session.py tests/integration/test_run_command.py tests/support/activation_run_program.py tests/unit/test_activation.py
uv run --locked ruff format --check src/git_harness/launch.py src/git_harness/session.py tests/integration/test_run_command.py tests/support/activation_run_program.py tests/unit/test_activation.py
```

Independently repeated old control from immutable1fad4b6 archive with only the
three changed test/helper files overlaid. Both pytest and spawned children use
old src via explicit PYTHONPATH; import-origin assertion precedes pytest.
[Full old control](independent-old-control.log):4 expected failures/11 preservation
passes in1.87s. Failures are immediate callback A-to-B, actual Core-owned child
A-to-B (original unverified-handoff error), completed-intent presence, and stale
exit deleting a replacement. Corrected source passes all these. Negative cases
exercise actual unrelated sibling, intent change during enrollment, unknown
child, wrong boot/birth/predecessor/harness/SID/shape and incomplete acknowledgment.
Duplicate launch, ordinary handoff, missing integration and native exit checks
pass within the239 selection.

No new native, Linux, full-suite or build campaign ran. This verifies the generic
correction, not the failed native former-source read or saved resume acceptance.
One developer same-controller native repeat remains a separate planned check.
No product/spec edits, task move or broader policy change. All reviewer checks
ended; native slot clear. AGENTS.md/LICENSE and peer uncommitted work preserved.
