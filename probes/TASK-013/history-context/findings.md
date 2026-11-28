# TASK-013 existing history read context

Product1e0ddee27a9dacab4b1ccb291946c4d44805d113 follows the already approved
FEATURE-002 R1 exact existing-context rule and manager coordination. It corrects
the remaining history consumer: selected native_session now has captured launch
context, while file-alias Target.launch_directory remains prospective new-launch
context. Read result identity must match the exact NativeSession REQUEST.

_Synchronization.read now captures that request once and validates the returned
session against its launch_directory. The private identity helper defaults to
the requested Target context for materialization/new-import validation; those
callers and owner/proof/cursor/history guards remain unchanged. No new public
field, wire shape, native capability or inferred ledger context.

143 activation/synchronization checks pass on macOS Python3.12.13, Ruff/format
pass. Two new ordinary enrolled-registration cases exercise a real file alias:
correct captured-root read checkpoints, and a result claiming the caller's
prospective file-parent context is rejected. Existing materialization/readback
regressions stay in the focused suite. The first test oracle used an empty fake
history and expected checkpoint instead of no_history; the fixture now supplies
one source event. No runtime workaround or requirement change.

From works/:

```
uv run --locked pytest tests/unit/test_activation.py tests/integration/test_synchronization.py -q --no-cov
uv run --locked ruff check src tests scripts
uv run --locked ruff format --check src tests scripts
```

No native/full/build repetition for this minimal neutral read validation. Earlier
SEND/native/full/package results remain at their exact b4 snapshot. Task013 stays
work/incomplete, launch target interface and root-family implementation are
separate owner-authorized work. Root AGENTS.md/LICENSE preserved.
