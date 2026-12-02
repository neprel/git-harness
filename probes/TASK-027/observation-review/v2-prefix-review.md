# TASK-027 historical-v2 correction review

Reviewer/1 accepts the private correction component at source
9878de35ffa46bc57d0aa30ab9ff7ed3680591c4, evidence a9a0a69.
This closes the concrete c3c6a4c saved-prefix selection finding; prior findings
and evidence remain unchanged. Whole TASK-027 is not accepted or moved.

The existing v2 cursor now selects historical non-meta candidate/emission rules
for current graph, saved graph and recursive stable-prefix decoding. The change
is private to Claude history. Selected channel users in the chosen legacy path
still conflict before canonical publication. Physical prefix/count/hash/offset,
branch/provenance and common immutable-format guards remain. Fresh v3 keeps its
channel-aware interpretation. No new marker, store, interface or migration.

Independent frozen a9a0a69 snapshot at
/tmp/git-harness-review-TASK-027-prefix/works:

- 198 focused tests pass in 9.86s: test_claude_channel_history.py,
  test_claude_history.py, test_claude_channel_native_proof.py,
  test_claude_channel_end.py, test_claude_channel_native_suite.py, plus the
  original observation-review/test_v2_prefix_selection.py from the repository.
  The latter executes the actual prior837 decoder as a positive Core control;
  both it and current-reader continuation now pass. Maintained tests also prove
  unchanged old three-row no-op, later explicit leaf, repeat and recursive pending
  prefix selection. Existing ordinary append/channel refusal/v3 cases pass.
- Full Ruff and formatting checks pass for all251 files.
- [Independent artifact verification](v2-prefix-artifacts.json): all95 runtime
  files match exact Git source, wheel and sdist; wheel9807c1da1daf77f43ac5262957ed8c228dee490198220746d6694c977c2ce1d3.
- Initial test command named two nonexistent files and collected no tests;
  corrected command above is the actual198-test verification. No product failure.

Reproduce from the frozen works with uv run --locked pytest on those five unit
files and the absolute original reviewer regression path, --no-cov -o addopts=''
-q --tb=short. The original regression needs the repository Git history for837;
its synthetic graph is not a new Native observation. Reviewer Native/model0.
Executor full2858Mac/Linux, distribution29 and clean-wheel393 results remain
executor evidence; this review independently checks the affected source/tests
and exact artifact bytes, without repeating unrelated full-suite work.

Selected channel history on existing real v2 canonical targets remains a material
compatibility boundary. This component acceptance is not an owner scope waiver,
common migration approval or whole-task/native/release acceptance. Manager must
reconcile that boundary before whole-task closure. Qualified fresh-v3 r8 evidence
and original failed-parser capsule remain as previously assessed; no new Native
run is necessary for this source correction. Root LICENSE/AGENTS untouched.
