# TASK-023 R2 correction

Product: c9fedd342973fe65fc2dd915c53df9fe45643b79. Reviewer finding and
unchanged reproduction: ../review-round2/review.md and
../reproduce-missing-owner-entry.py. Prior failed evidence is preserved.

Missing selected activation proof cannot select the weaker legacy offline gate.
Retained ledger identity flags loss only; it never reconstructs current proof.
For optional enrollment and a declared optional predecessor, missing or
unprovable local legacy ownership blocks even when the entire owner file or
ledger was lost. Registration and launch enforce this before logical probes.
Ordinary adapters without activation history retain legacy offline restore.
Verified legacy migration remains supported. New labels exclude retained labels
and the predecessor label so a legacy handoff cannot create ambiguous aliases.

An existing uncommitted intent may restage its exact successor proof from the
validated durable intent with the exact predecessor pair still present. This
is the approved recovery path; a lost current predecessor entry is never
reconstructed. Regressions cover both cases and preserve frozen pending intent,
descriptor, labels, proofs and enrollment requests on refusal.

The original reproduction now reports replacement_refused=true and
descriptor_unchanged=true. Twenty-two added parameterized cases cover old
CURRENT/UNKNOWN versus logical OFFLINE; missing selected entry/entire file/
empty map/stripped activation/plain legacy shape; noncapability downgrade;
valid dead legacy migration; uncertain legacy process; ordinary legacy restore;
pending intent loss/exact restaging; retained label collisions; and launch loss.
These are neutral contract checks, not native support evidence.

Reproduce from works/:

```
uv run --locked python ../probes/TASK-023/reproduce-missing-owner-entry.py
uv run --locked pytest tests/unit/test_activation.py tests/unit/test_session.py tests/unit/test_activation_io.py tests/unit/test_workers.py -q --no-cov
uv run --locked pytest -q --cov-report=json:../probes/TASK-023/correction-r2/coverage.json --junitxml=../probes/TASK-023/correction-r2/junit.xml
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
uv run --locked python scripts/lint_workflows.py
uv build
uv run --locked python scripts/verify_distribution.py
uv run --locked python ../probes/TASK-023/linux-verify.py c9fedd342973fe65fc2dd915c53df9fe45643b79 /ABS/UNUSED_OUTPUT
uv run --locked python ../probes/TASK-023/correction-r2/verify-artifacts.py
```

The Linux driver archives that exact committed works/ and .github/workflows/,
uses the retained image with no host mounts, network none, cap-drop ALL,
no-new-privileges and finite resource bounds, and always removes its container.
Its exact commands/image/source identity and results are in linux/. Package
byte comparisons include all eleven foundation modules and the twelve sdist
source/document paths. Verification.json records source and artifact hashes.
No native invocation, user session, inference, dependency/pin change, built-in
capability change, hosted/release acceptance or publication is claimed.
