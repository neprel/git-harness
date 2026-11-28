# TASK-013 launch runtime directory correction

Reviewer/1, 2026-11-28. Exact product
`10f4145133516ab755d82640d3b073ea175a8187`.
**Scoped correction verified; no correction requested.**

Inspected complete two-line launch_lease change and ordinary OS regression.
The target runtime is explicitly created0700 before mutation_lock recursively
creates its separate nested launch-lease runtime. Therefore parents=True no
longer creates the target runtime with default ancestor permissions0755 under
umask022. Existing directories are not chmodded; an existing0755 runtime retains
its mode and accepted private_runtime validation still refuses it.

Independent exact git archive `/tmp/git-harness-review-TASK-013-runtime-dir`.
Commands from works/, with actual shell umask022:

```
uv run --locked pytest tests/unit/test_launch.py tests/unit/test_activation.py --no-cov -q
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
```

**141 pass**, CPython3.13.0; Ruff/format pass (130 files).
[Focused log](focused.log), [source/umask summary](verification.json).
The real-directory test checks new0700 and unchanged existing0755/refusal while
holding actual launch lease, restoring its test umask in finally.

No native/full/build campaign needed for this minimal creation-order correction.
Uncommitted Service.Info/native connection draft excluded by exact snapshot.
No acceptance of that draft, full launch wiring/native replay or full TASK-013.
Task stays work/incomplete; developer retains its own separately coordinated
native slot. No product/spec edit or lifecycle move by review. Owner AGENTS.md/
LICENSE and peer changes preserved.
