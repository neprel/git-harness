# TASK-013 shared history read-context assessment

Reviewer/1, 2026-11-28. Exact product
`1e0ddee27a9dacab4b1ccb291946c4d44805d113`.
**Scoped correction verified; no correction requested. TASK-013 remains incomplete.**

Inspected entire change and every read/identity call site. Read now captures one
NativeSession request and checks result harness/SID/context against that request,
including MissingHistory. Selected existing registration obtains context through
validated native_session binding, not caller file-parent or retained ledger.

The private identity helper's default remains strict requested Target context.
New materialization calls identity(written.session, source) before any readback;
its later read(native=written.session) therefore cannot turn a wrong-context
writer response into a valid import. Other new-write/import identity calls and
owner/writer/cursor/history guards are unchanged.

Two new ordinary file-alias cases validate correct captured-root checkpoint and
reject a returned prospective file-parent context. This implements the already
approved reference interpretation without new fields/interface/requirements.

Independent exact git archive `/tmp/git-harness-review-TASK-013-history-context`;
commands from works/:

```
uv run --locked pytest tests/unit/test_activation.py tests/integration/test_synchronization.py -q --no-cov
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
```

**143 pass**, CPython3.13.0; Ruff/format pass (128 files).
[Focused log](focused.log), [source verification](verification.json).
No native/full/build repetition needed for this small neutral validation change.
Prior SEND/native/full/package results stay qualified at their exact revisions.
No new-write/launch-context relaxation, product/spec edit or task lifecycle move.
Native resources clear; full TASK-013, launch-path and root-family implementation
acceptance remain separate. AGENTS.md/LICENSE and peer work preserved.
