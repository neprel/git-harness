# Root-family activation

Product `d750b8311e55bd64a03063996b7ce8a887f3ea46` implements owner-approved
FEATURE-009 R1 / CHANGE-004 D3 clarification. Registered native SID is the
verified root. Descendant views retain that activation; missing or invalid
ancestry returns unknown without retiring it. Unrelated roots retire the old
activation before enrolling a new one. Returning to a retired root creates a
fresh token. No common protocol, fields or dependencies changed.

The pinned SDK `data.session.get(sid)` reads actual reactive cached metadata.
Its `root(sid)` fallback returns the input for missing metadata, so that method
alone is not root proof. The implementation follows explicit parentID links,
checks each returned ID, and bounds/cycle-checks traversal. It does not fetch
missing ancestry or infer it from registration/ledger entries. Unknown remains
unknown until native metadata becomes available.

## Verification

- `eligibility.ts`: actual product bridge with synthetic reactive native metadata
  and helper fixture; initial child registers root; root/child/background stability;
  missing metadata, cycle and mismatched ID are unknown on owned/external paths;
  unrelated root retirement and fresh reentry. Local Bun1.4.4/macOS ARM passes.
  Exact previous b4a45d7 bridge fails initial-child/root assertion (retained log).
- `cleanup-capture.ts`: prior lifecycle fixture copied with complete native
  metadata API required by this policy. Current, retired, missing/replaced endpoint,
  frozen environment and refusal-after-loss checks pass. Original historical
  fixtures and their evidence are unchanged.
- 1473 portable tests pass on macOS and isolated Linux ARM; one deliberate native
  deselection, no skips. Actual branch coverage85.3676%/85.5817%. Ruff/format,
  wheel/sdist build and29 distribution checks pass. All55 package Python/TS files
  agree between native source archive, wheel and sdist. See verification.json.
- `native-second`: exact installed wheel, real pinned Linux ARM OpenCode2.0.23
  TUI/backend, actual native root→child→grandchild ancestry. Fixture explicitly
  hydrates actual SDK metadata through its existing sync API before selecting
  native UI routes; it does not supply Core owners or fake registration.
  Initial grandchild registers root. Root/child/grandchild/background retain exact
  registration/proof bytes, full enrollment, responder and one real1h timer.
  Two public CLI messages reach root once; raw official child exports have no
  user input. Unrelated root changes label/token and stops old timer. Returning
  root gets fresh label/token. TUI/backend normal exit0; backend remains alive
  after view exit;2 fixed loopback-provider calls, no paid inference.
- Full native child audit and positive IPv4/IPv6/DNS denial checks pass. Both
  disposable containers have no mounts/network and were removed. Native slot clear.

## Preserved failure

`native-first` reached descendant stability and root delivery, then the fixture
used the product history decoder for child exports. That decoder deliberately
rejects parentID history. The fixture failed and forced TUI cleanup; backend
exited normally and container was removed. `first-exact.py` preserves its script.
Second run changes only that observation to raw official native export; no
product, timeout or history guard change. Do not relabel the first run as passing.

## Reproduction and limits

From works/: run Bun with `eligibility.ts`/`cleanup-capture.ts` and product bridge
path as their argument. `uv build`; `uv run --locked python
../probes/TASK-013/root-family/generate.py d750b8311e55bd64a03063996b7ce8a887f3ea46`
freezes exact source and matching wheel. Run `uv run --locked python
../probes/TASK-013/run-native-probe.py native-root-family.py UNIQUE_UNUSED_DEST`.
Portable Linux driver is probes/TASK-023/linux-verify.py with exact revision and
unused absolute output directory. Keep source unchanged during verification.

This is scoped component evidence. Public run/exact-target handoff, history,
reload/race completion, macOS native integration and TASK-018/all-route gates
remain incomplete. No full TASK-013 acceptance. Root AGENTS.md/LICENSE preserved.
