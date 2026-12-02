# TASK-013 reference R1 correction

Product `508f999aba4f840b8b2056c553c891c7713449ac` corrects reviewer91bea32.
Existing directories reach candidate lookup before configured-filename/JSON
inference; absent explicit configured files/JSON remain unchanged. No native,
common owner contract, launch-context or capability changes.

179 session/activation/GC tests pass on macOS Python3.12.13; Ruff/format pass.
Three new parameterized ordinary tests cover existing project.json, role1 with
FILE=1, and equal DIR/FILE=state. Each covers no-registration completion,
create=False/True existing registration selection and direct-file precedence.
The original unchanged reviewer reproduction selects the expected regular file
in both scenarios/read and init/run modes. Logs are adjacent.

From works/:

```
uv run --locked pytest tests/unit/test_session.py tests/unit/test_activation.py tests/unit/test_worker_gc.py -q --no-cov
uv run --locked python ../probes/TASK-013/references-review/reproduce-directory-classification.py
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
```

No native/full/build repetition for this small classification correction.
Earlier1449 Mac/Linux and29 distribution results remain explicitly at3c8a108b,
not relabeled as508f999. TASK-013 remains work/incomplete; original reviewer
assesses this correction before acceptance. Owner AGENTS.md/LICENSE preserved.
