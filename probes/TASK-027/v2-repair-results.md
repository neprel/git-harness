# TASK-027 legacy-v2 private correction component

Source `c3c6a4c0eeed60a5359c23bc4d2fb2496dbbcfd6`, following promotion7bbc4be and
import-oracle correction9e87771. Manager authorized the minimum private repair
after original reviewer independently confirmed the real-Core format conflict.
No Native/model invocation, common interface/guard change, migration, hidden
marker, store or dependency is added. Whole TASK027 remains assigned/incomplete.

## Confirmed defect and precise behavior

The prior decoder accepted ordinary v2 prefix and emitted v3, but real Core's
immutable-format checkpoint guard correctly rejected that lineage change. Earlier
decoder-only compatibility acceptance was reopened. Historical repro against
9e87771 is in final-v2-cursor-findings.md/test_final_v2_cursor.py/log; its asserted
conflict is expected NOT to occur after this correction. Initial standalone
fixture collection failure and mark warning are retained; no Native involved.

The reader now retains v2 output for ordinary legacy no-ops and appends. It keeps
all exact physical-prefix, branch, record count and canonical event validations.
If the selected graph includes a recognized channel USER, it conflicts before
canonical publication, whether in an affected old prefix or a new suffix. It
does not blanket-refuse unrelated inactive/off-graph metadata. Fresh v3 behavior
and the independently accepted r8 graph/finalization path remain unchanged.

This is a necessary information boundary under existing inputs: an old omitted-
USER v2 result and a hypothetical new preserved-USER v2 result can have identical
Native bytes and all eight cursor fields. ReadHistoryRequest carries no prior
canonical prefix to distinguish them. Relabeling alone, a hidden marker or
implicit lineage waiver would be unsafe/out of scope. Ordinary continuity is
restored, but channel adoption on an existing v2 canonical target is STILL a
MATERIAL compatibility limit. Docs describe actual behavior, not an implicit
waiver of the existing-TUI/history requirement. Manager/owner reconciliation is
required before whole-task acceptance; do not close TASK027 based on this report.

## Actual Core regressions

The portable tests use real storage.read/Claude codec, Core synchronize and
HistoryStore with fake Native boundary facts. They establish a genuine ordinary
v2 checkpoint, then verify no-op, ordinary append, repeat/no duplication and
exact preserved v2 lineage. A selected new channel suffix conflicts without
changing canonical snapshot or Native bytes. An inactive off-graph channel row
can advance/repeat its valid legacy metadata checkpoint without a blanket ban.
Existing affected-old-omission refusal and actual fresh-v3/full22row graph,
real-worker End/captured Environment, failed-sync stop and replacement protections
remain in the focused/full cohort. No common policy relaxation is used.

## Verification and artifacts

-111 focused codec/Core/End/actualgraph checks pass, no initial product failure.
-2856macOS portable pass/10native excluded/four existing forkpty warnings.
 True branches3848/4514=85.24590163934427%.
-2856LinuxARM portable pass/10native excluded; true branches
 3854/4514=85.37882144439521%.
 Existing private456image used ONLY for Python tests/installed OS tmux/OpenSSL;
 no Native invocation. Networknone/no mounts/2CPU/2GiB/256PIDs/capdropall/no-new-privs;
 all95installed runtime bytes verified against current wheel/containerremoved.
-Ruff lint+format251files and requirements metadata pass. uv build succeeds.
-Unchanged distribution verifier29checks pass; clean installed-wheel cohort391pass.
-All95Git/current-source/wheel/sdist runtime files exact; v2-repair-git-package.json.
 Existing sdist policy excludes repo tests/scripts; unchanged, no fake helper parity.

Wheel: works/dist/task027-v2-repair/git_harness-1.0.0-py3-none-any.whl
SHA256:042e0730e12b05a2a85d54a6a5a92308d8a3cc887602b3f09abcea20d4681bea
Sdist: works/dist/task027-v2-repair/git_harness-1.0.0.tar.gz
SHA256:5b31cf8257f4709bd3623a7063c2b1f52f4db6d172697f9a389ce5f3b4be025b

Raw v2-repair-* logs/drivers/Linux/package reports retain commands. From works/:
uv run pytest -q --tb=short; uv run coverage json; uv run ruff check src tests scripts;
uv run ruff format --check src tests scripts; uv run --locked python
scripts/report_ci.py --requirements; uv build --out-dir dist/task027-v2-repair.
The two QA drivers need fresh output paths and deliberately refuse overwriting.
No further native case was run, nor is one needed for this private lineage repair.

## Earlier final-promotion cohort retained

final-* records preserve2853macOS/2853Linux-r1,29distribution/388wheel/95runtime.
First Linux cohort2852pass/1stale global-noSEND assertion failed; corrected to
check actual unresolved import retains original alpha/A registration,4Mac cases
and fullLinux-r1 pass. Initial helper port failures (isolated PATH, missing TLS
request helper and HOME fixture collision) are preserved and corrected before
final successful tests. Extra attempt to find native test helpers in sdist was
invalid because established packaging excludes tests/scripts; no build policy
change. Promotion/runtime code plus maintained current-package Native case are
in7bbc4be, independently assessed in promotion-interim-review.md; this phase did
not execute that Native case. The historical Native r7/r8 originals are untouched.

Root owner LICENSE/AGENTS changes were never modified or staged. TASK018,
all migration routes/hosted release and whole TASK027 acceptance remain separate.
Return exact component to original reviewer; manager handles legacy owner decision.
