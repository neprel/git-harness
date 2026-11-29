# CHANGE-008 approved captured-origin persistence checkpoint

Product b6a3cd4 implements the owner's approved exact six-field private context
reuse. This is a common persistence/routing component, not owned-server/native
queue/default-mode/task acceptance. Public Codex Adapter is still unchanged.

## Implemented

Existing selected descriptor proof may contain native_contexts, bounded to the
saved harness SIDs. Each slot has exactly target/descriptor/boot/owner/
launch_directory/history_context. Source/SID/label/socket are derived from the
original descriptor. Common code does not parse native opaque context. Actual cwd
is canonicalized and separate from Target caller hints; no NativeSession field,
public operation, new locator file, history index or registry is added.

Legacy registration and optional activation proof construction carry only the
previously CURRENT exact proof's slots. Changed SID or a genuinely new selected
owner without verified context cannot borrow the prior selected locator. Metadata
is staged with the existing owner proof before descriptor publication and included
in activation intent digests before sealing; existing lease/owner/enrollment/CAS
and rollback predicates remain. Unpublished proof entries are not scanned/promoted.
The current proof carries former saved sources across subsequent switches despite
legacy entry pruning and public endpoint removal.

Selected/current and retained legacy sessions reconstruct actual cwd/context and
needed prior socket from that committed metadata. Historical owner data never
replaces current owner/enrollment authority. Enrollment-matching context must match
its exact tuple/cwd; all existing distinct enrolled writer references remain.
Shared history preserves a non-null proof locator when a checkpoint lacks one and
refuses provided context conflicts. Launch source checks reuse legacy locators
without discarding the distinct saved-checkpoint checks beside enrolled references.

owner_from_entry/registered_owner, explicit user stop/--gc and original-receipt
worker stopping do not validate locator metadata. A malformed origin makes routing
uncertain, without making cleanup depend on history availability.

## Verification and preserved failures

25new synthetic regressions include actual private Codex codec materialization/read
through cold origin after backend-process death, three other harness switches,
public socket removal, no history/index.json and unrelated malformed caller home.
Also cover actual cwd versus alias hint, exact slot fields/owner/source/target,
missing selected proof, pre-descriptor publication failure and staged orphan,
changed-SID pruning, enrolled-other-harness context carry and intent sealing,
checkpoint None/conflict, old absent context and both explicit/receipted cleanup
with malformed locator metadata. Python helper processes are literal test children,
not native clients/agents or inference.

Initial targeted run187pass/7fail exposed three implementation compatibility issues:
strict enrolled-entry schema rejected new optional field; launch routing conflated
separate enrolled/checkpoint references; final availability-report construction
reread an unreadable proof. Corrected runtime while retaining original assertions.
Expanded third run197pass/1fail had a new test retry with a new activation token;
existing guard correctly refused. Fixed that fixture to retain its original pending
candidate, no runtime guard change. All failed logs remain.

Final234focused Core checks PASS. Frozen **2046 macOS Python3.13.0 and2046 LinuxARM
Python3.12.12** portable checks PASS/5explicit native deselections/no warnings;
actual branches in durable-context-verification.json. Ruff166format/workflow lint/
build/29clean distribution checks pass. All68runtime wheel/sdist bytes equal Git;
actual isolated-wheel config/cold End refusal/native codec/committed six-field
proof restoration and cwd-alias checks pass. Reproduce via
`uv run --locked python ../probes/TASK-011/durable-context-package-check.py` after
building exact b6a3cd4. All executor checks/containers ended/native0.

Original reviewer source/portable/package checkpoint assessment requested. The
approved native supervisor, before-turn root discovery, queue admission and
original-receipt finalizer are the next implementation scope. They require their
own installed source and exact bounded native preflight; this checkpoint does not
relabel earlier8815 native helper evidence as execution of the new common code.

## Reviewer R1 correction

Reviewer independently found that retained enrolled context matched RuntimeOwner
and cwd but omitted exact boot. RuntimeOwner has no boot field, so another valid
boot could attach. Corrected by comparing the existing slot.boot with the exact
enrollment.owner.key.boot before attachment; mismatch refuses. No new token,
field, protocol or authority predicate is introduced. Added the independently
modeled enrolled→other-harness transition, wrong-valid-boot control and unchanged
explicit/original-receipt worker cleanup checks.

235relevant registration/activation/launch/context checks PASS, plus the reviewer's
original repro_boot_mismatch.py copied byte-for-byte into a temporary pytest module:
1PASS (removed after run). Focused Ruff PASS. Logs durable-context-R1-*.txt retain
results. This is the manager-requested narrow correction gate; earlier2046 full
matrix/package evidence stays explicitly b6a3cd4, not relabeled as corrected-source
verification. Mac runs are portable/fake only; native Codex/Claude0 and all literal
Python children exited. Unrelated in-progress Codex RPC queue draft is not included
in the correction commit; no full-suite claim is made for that draft.
