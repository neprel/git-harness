# TASK-016: scoped fixture corrections and Agy diagnostic

Exact coherent source `573ce004d3a7eea6cde79bd8784ef09aa045ece5`
(`bd54bf60` + manager-selected diagnostic `573ce004`). These ordinary counters
prove fixture gaps. They do not prove the physical causes of CI47310524004.
That run remains FAIL, independently NOT ACCEPTED atce76da8c.

[Verification](verification.json) records Mac263PASS9.90s/Linux263PASS23.09s,
zero skips, matching clean source/runtime111, removed disposable offline Linux
container and same focused cases on both OSes. Each OS: three loopback vectors,
eight ordinary renderer actors and two actual-handler blocked-cleanup children;
all owned children/descendants ended. Current runtime/wheel remains unchanged.
Ruff/format334, acceptance map and installed dependency checks pass. Collection
now Mac4804/Linux4798 (+one diagnostic test parameter); Native stays12eachOS.
No full-suite/build/Native/help/version/inference or workflow replay was run.

## Scoped changes

- Functional absent-row unit case uses `duration(DEFAULTS.timeout)` (15s) instead
  of1s. Actual assertions/body remain exact; dedicated expiry/deadline tests are
  untouched. [Loopback evidence](../opencode-functional-budget/mac-counter-current.json)
  shows delayed firsthealth1.2s yields original genericUNKNOWN at1s but passes
  unchanged busy/current assertions under existingdefault15s. Three vectors on
  both OSes; no product budget increase or retry.
- Channels Renderer.tmux uses regular temporary stdout/stderr files instead of
  captured pipes, retaining exact command/env/return/error/decode/2s semantics.
  Actual old/current methods with ordinary Python actors show rootexit0 plus
  inherited held pipe falsely times out in old method; current returns exact
  frame. Actual rootstall and nonzero7 remain failures in both methods. Source
  data, not a claim about actual hosted tmux descendants.
- Existing Channels exception handler calls existing `self.save()` before
  unchanged cleanup. Actual old/current handlers in ordinary children blocked
  during cleanup show current existing error fields persisted while old state
  loses error; both children exit1, neither is acceptance. No new fields,
  stages, report schema, completion gate or cleanup authority.
- Existing cycle last-frame path includes Antigravity alongside Claude using
  identical captured frame, masking/controlled_view/bounds and closed16KiB path.
  No extra capture/cursor/query/input/timing/confirmation change. Existing test
  now covers both names and partial confirmation text, unknown content/spacing,
  credential/path/session/PID masking, one screen/pump and zero input/cursor.
  There was no existing close-input record, so no first/secondkey fields added.
  This is optional cached diagnostic, not input authority or an Agy close fix.

[Earlier controls](source-controls.json) qualify bd54 before the later minimum
Agy condition change; coherent AST comparison verifies cycle differs only in that
condition. All other cycle/standalone recipes, original close/exit/lifecycle/history
success gates, product sources, workflows, pins, provider, finite deadlines,
closed helper/16KiB limits, dependencies and specifications remain unchanged.

Initial focused command passed117tests but omitted --no-cov and correctly failed
full-project85% coverage requirement (12.42% focused coverage); corrected focused
command117PASS2.24s. First ordinary renderer counter assertion lacked case context;
adding assertion context and unchanged repeat passed8cases, including actual
rootstall/nonzero refusal; no product oracle changed. Probe formatting/import/path
setup errors were corrected before final clean-snapshot runs. All final counters
and checks succeeded on both OSes. Existing oldCI/finalized collectors, owner dirt
and rootLICENSEfac6 are preserved. TASK016 remains WORK, no Release/push/retry.
Original reviewer coherent source assessment is required before manager nexthead.


## Focused reproduction

From `works/` at source573ce004:

```sh
uv run --locked pytest --no-cov -q tests/unit/test_opencode_missing.py tests/unit/test_opencode_api.py tests/unit/test_claude_channel_native_suite.py tests/unit/test_cycle_claude_observation.py tests/unit/test_cycle_controller.py
```

The clean Linux snapshot uses the same five files and `--no-sync` with the
accepted wheel installed offline, existing image dependency environment,
`PYTHONPATH` set only to the snapshot `works/` root, networknone/init/umask022
and UID1000. See linux-cleanup.json for limits and successful exits. No Native
clients are executed by this focused selection or the three ordinary counters.
