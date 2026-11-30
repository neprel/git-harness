# TASK-027 P1 historical-v2 selection correction

Source `9878de35ffa46bc57d0aa30ab9ff7ed3680591c4`. Corrects reviewer return of
c3c6a4c/3b20260; original defect/repro/control retained in
observation-review/v2-repair-review.md and test_v2_prefix_selection.py.
No Native/model execution, common interface/guard change, hidden marker/store,
migration or dependency. Whole TASK027 remains assigned/incomplete for the
manager/owner's material existing-v2 channel compatibility decision.

## Defect and correction

A real prior-v2 checkpoint can include ordinaryUSER+assistant plus an unselected
channel-shaped metaROOT without a last-prompt. Later Native appends only a
last-prompt choosing the same ordinary assistant. The previous repair retained
formatv2 but reconstructed its saved prefix with v3 channel candidate selection,
so it falsely reported a branch rewind. Original actual837-reader control passes;
c3c6a4c reader fails. An unchanged-file no-op also needs the historical selection.

The private decoder now derives historical selection from the existing v2 cursor
format. Both current graph and saved-prefix graph use original non-meta v2
conversation/leaf selection and event interpretation. Recursive stable-prefix
decoding propagates the same mode. Fresh/default/v3 mode stays channel-aware.
This is not a stored discriminator, format relabeling or common-policy waiver.

The selected channel guard remains: a channel USER on the chosen legacy path,
through an explicit leaf or assistant ancestry, conflicts before canonical
publication. Unselected unrelated metadata is not silently promoted or blanket-
refused. All byte/hash/count, branch, prior-event/provenance and common immutable-
format checks remain. No canonical prefix or Native file is rewritten.

## Verification

115 focused checks pass, including BOTH original reviewer's actual837-reader
control/current-reader Core regression, ordinary continuation/new selectedchannel
refusal/affected old omission/real worker End and actual fresh-v3 graph cases.
Maintained tests add exact known prior-v2 checkpoint/no-op/later-explicit-leaf/
repeat behavior and a deferred ordinary descendant whose stable prefix contains
an unrelated metaROOT. That latter case fails if recursive decoding loses v2
selection. Maintained tests use current code and a known v2 cursor fixture; only
the independent reviewer control executes the old Python decoder, never Native.

2858macOS portable pass/10native excluded/four existing forkpty warnings; true
branches3848/4514=85.24590163934427%.
2858LinuxARM portable pass/10native excluded; truebranches
3854/4514=85.37882144439521%.
Private existing456image runs only Python tests with existing tmux/OpenSSL;
networknone/no mounts/2CPU/2GiB/256PIDs/capdropall/no-new-privs, container removed.
All95 installed runtime bytes match new wheel. No Native client/model invoked.
Ruff lint/format251 and requirements metadata pass; uv build succeeds.
Unchanged distribution verifier29checks and clean installed-wheel393checks pass.
All95Git/source/wheel/sdist runtime files match (v2-prefix-git-package.json).

Wheel: works/dist/task027-v2-prefix/git_harness-1.0.0-py3-none-any.whl
SHA256:9807c1da1daf77f43ac5262957ed8c228dee490198220746d6694c977c2ce1d3
Sdist: works/dist/task027-v2-prefix/git_harness-1.0.0.tar.gz
SHA256:6eb6440661665e9d24de9d3e196729c2162244e521bea4009568395c662b4744

From works/: uv run pytest -q --tb=short; uv run ruff check src tests scripts;
uv run ruff format --check src tests scripts; uv run coverage json;
uv run --locked python scripts/report_ci.py --requirements;
uv build --out-dir dist/task027-v2-prefix. QA drivers use fresh evidence paths
and deliberately refuse overwriting. Logs/commands retained in v2-prefix-*.
No additional failed executor product run occurred in this correction phase.

## Remaining decision is not waived

This fixes valid ordinary-v2 continuity. Selected channel history on a real v2
canonical target still cannot safely change interpretation under the unchanged
cursor/common contract. That is a material existing-TUI/history compatibility
boundary, NOT a documentation-only waiver. Manager/owner reconciliation precedes
whole-task acceptance. Fresh-v3 r7/r8 qualified actual evidence stands; no replay
is needed for this private source correction. Original9Native bundles and root
owner LICENSE/AGENTS changes remain untouched. TASK018/routes/hosted release open.
Return corrected component to original reviewer; keep TASK027 in assigned work.
