# TASK-011 durable context review — correction required

Reviewer: reviewer/1. Exact product b6a3cd4/evidence5a49337. This component is
returned to developer/1 for R1 below; TASK-011 remains in its existing work state.
Prior component/native verdicts are unchanged. No product code was edited.

## R1 — retained enrolled context omits exact boot comparison

session.retained_native_sessions attaches a saved history_context to a matching
enrollment after comparing runtime_owner and cwd, but never compares the slot's
boot with enrollment.owner.key.boot. RuntimeOwner contains label/process/runtime
ID, not boot. _native_contexts validates only boot syntax for a former source.
Thus a different valid boot value is accepted and the context is returned with
that independently retained enrollment instead of remaining unknown.

This contradicts approved CHANGE008's original owner/boot binding and exact
validation of retained metadata. It is a consistency defect in existing fields,
not a request for another token, framework or authority mechanism. Compare the
available exact boot as part of matching an enrolled reference; disagreement
must refuse, while preserving distinct enrolled writers and origin-independent
worker stop.

Independent portable reproduction in repro_boot_mismatch.py:

1. Register the existing synthetic enrolled harness with opaque history origin.
2. End its literal Python test process and register another harness, carrying the
   former slot in the newly selected proof.
3. Change only that former slot's boot to another syntactically valid identifier.
   Original enrollment, descriptor, owner and cwd remain unchanged.
4. Request retained_native_sessions for that exact enrolled source.

Expected: uncertainty/refusal. Actual: no exception; the mismatched context is
attached. boot-mismatch.log records the failing assertion. Reproduce by copying
the probe test into tests/unit/test_review_context_boot.py in an isolated b6a3cd4
snapshot, then from its works/ run:
`uv run --locked pytest -q tests/unit/test_review_context_boot.py --no-cov`.
It uses only literal Python test children and synthetic endpoints, no native CLI,
owner home/config or inference. Existing runtime need not gain any field.

## Independent verification

- Exact isolated macOS Python3.13:2046 pass/5 native deselected,67.23s; actual
  branch85.8272%, combined90.9012%, no warnings. macos-full.log/coverage.json retained.
- Exact Linux ARM Python3.12.12 Docker:2046 pass/5 native deselected,72.95s;
  actual branch85.9684%, combined91.06%; Ruff pass, no warnings. Existing portable
  image91ef/network-none/no mounts, container removed. linux-check.py and linux/
  contain reproducible source hash, commands, reports and logs; native0.
-68 source/wheel/sdist runtime files and reported artifact hashes match exact
  b6a3cd4. Re-executed actual isolated installed-wheel context restoration/cwd alias/
  native-codec/config/cold refusing hook check passes. Native harness execution0.

The full suite misses R1. The other inspected source paths use the exact six keys,
current-proof-only carry, publication/intent sealing, known context precedence,
former-source routing, no orphan promotion and origin-independent stop as approved.
No broader redesign or unrelated change is requested. Return correction to the
same reviewer with the focused regression and relevant checks; native composition
still requires later source review and exact Linux Docker preflight.

Owner's current Codex/Claude constraint is applied: native binaries including
help/version only in fresh private Linux Docker, no owner-home mounts/state and
local mock APIs only. This review ran no Codex/Claude native client at all; macOS
work above is portable/fake only. Root AGENTS.md/LICENSE and peer source edits
remain untouched. Both independent test runs and the Linux container are finished.

## R1 corrected re-review

Product92af425/evidenced35e44c independently closes R1. Scoped durable-context
component accepted; earlier finding and failed reproduction above remain preserved.
The only runtime change compares the slot boot with the matching retained
enrollment's exact key.boot before attaching context. The source adds no field,
token, locator or authority mechanism and leaves worker-stop behavior unchanged.

Independent exact snapshot /tmp/git-harness-review-TASK-011-92af425/works:
locked uv/Python3.13; native_contexts, activation, activation_io, session, launch
and the original byte-identical reviewer reproduction:241 pass in4.61s. The
original repro now passes, as does the new product regression including explicit
and original-receipt stop independence. Ruff on changed session/test files passes.
All tests use synthetic/literal Python processes; Codex/Claude native0, owner
home/config untouched and all test children exited.

Per the manager's focused gate for this two-line runtime correction, no full
matrix or distribution rebuild repeated. The independently passing2046 Mac/Linux
matrix and package bytes above remain specifically b6a3cd4; they are not relabeled
as92af425 or as verification of the unrelated live RPC draft. Public adapter,
wrapper/native queue/native composition/default support and whole TASK011 remain
unaccepted. Future native checks require source review and exact preflight in
fresh private Linux Docker only, without owner-home mounts or paid inference.
