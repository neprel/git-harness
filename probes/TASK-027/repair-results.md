# TASK-027 channel history and direct End source repair

Source: `6943df31f128d15a6dfbfa3eaaea6f69b47b1091`. This is the minimum
manager-authorized Claude-only repair after the qualified r7 observation.
No Claude/native/model invocation occurred in this phase. TASK-027 remains
assigned and incomplete; exact original source review and revised native
preflight/new manager scope remain required. TASK-018 stays open.

## Behavior and limits

The reader recognizes only observed2.1.295 USER/isMeta:true/roleuser/string
`<channel source="git-harness">` envelopes with a nonempty literal body. It keeps
the envelope unchanged, excludes sidechain/compact/transcript-only records and
retains normal active-graph and prefix selection. Graph-v3 cursors accept an
unaffected graph-v2 prefix; a graph-v2 prefix containing a recognized channel
user conflicts rather than rewriting/backfilling committed canonical history.

The portable fixture retains actual r7 user flags/content/UUIDs but deliberately
reduces the graph to a linear user/assistant pair and supplies normal provenance.
The complete actual ancestry was not captured. The r7 aggregate loss counters do
not identify a particular omitted UUID. This repair does not import off-graph
metadata; corrected-package full native graph/history verification remains open.
The original r7 raw bundle is unchanged; observation-r7-results.md now makes
these qualifications explicit.

Direct SessionEnd independently checks its actual pinned Native parent executable,
PID/birth/UID/cwd/explicit opt-in and captured environment/profile. It derives the
selected target from that environment and requires existing local owner proof,
exact direct runtime identity (target/cwd/home/SID/parent/boot), native origin and
captured history context. It rechecks the process/record before capturing the
existing Receipt. Caller JSON target/owner/receipt is not authority. The MCP child
may already be dead. Owned helper registration delegates to its original helper.
No new store, daemon, common interface, capability, dependency or flag is added.

Existing finalize uses captured Environment and expected owner/source for sync
and stop. Direct End shares a private2s budget inside the managed3s hook timeout;
owned defaults remain15s/5s. Stop is attempted after failed sync. Unpaired,
delayed/replaced callbacks leave newer owners alone; disabled history stays disabled.
MCP EOF still does not finalize a live Native parent.

## Verification

- macOS:2761 portable passed/9 native deselected, four existing forkpty warnings.
  True branches3846/4512 =85.23936170212765%. See repair-full.log and
  repair-coverage.json. Headline statement+branch percentage is not this metric.
- Linux ARM Python-only private image:2761 passed/9 native deselected;
  branches3852/4512 =85.37234042553192%. All95 installed runtime files match the
  new wheel. Network none, no mounts, bounded CPU/memory/PIDs, capabilities dropped;
  container removed. See repair-linux/linux-report.json, commands and full log.
- Full Ruff lint and format pass (243 files); requirements metadata check exits0;
  uv build succeeds. See repair-all-lint.log, repair-all-format.log,
  repair-requirements.log and repair-build.log.
- Unchanged distribution verifier:29 checks pass. Clean installed-wheel Claude
  history/lifecycle/channel/routing regression cohort:292 pass. See repair-package/.
- All95 Git source/wheel/sdist runtime files match exactly; hashes in
  repair-git-package.json and repair-package/package-report.json.
- Real Core sync tests preserve literal content, idempotence and Native bytes;
  affected old canonical cursor refuses without rewrite. End tests use fake
  Native OS facts with actual Core HistoryStore/disposable real worker processes,
  actual stop, failed-sync stop, disabled history, parent races and different-PID
  replacement owners with same/fresh SID. They do not establish actual Native
  hook behavior or full Native graph selection.

Initial test failures in repair-codec-initial.log were incorrect test calls to
HistoryStore.read, corrected to snapshot; subsequent focused/full cohorts pass.
No failed native attempt, hidden retry or paid inference occurred in this repair.

## Artifacts and reproduction

Wheel: works/dist/task027-repair/git_harness-1.0.0-py3-none-any.whl
SHA256:6d642156620ac6b44119b7c54d39ae6c7d432b494da52f4da5a8d1ea4f9ea008

Sdist: works/dist/task027-repair/git_harness-1.0.0.tar.gz
SHA256:d8ba41a277a59698403380ed5e0abc5a0b45b5d4e9bfa49b651ed942a669716e

From works/: uv run pytest -q --tb=short; uv run coverage json;
uv run ruff check src tests scripts; uv run ruff format --check src tests scripts;
uv run --locked python scripts/report_ci.py --requirements;
uv build --out-dir dist/task027-repair.
repair-package-check.py and repair-linux-check.py are reproducible drivers run
with uv from works/. They create fresh evidence directories and intentionally
refuse overwriting existing results; use a separate checkout/fresh evidence path
for replay. Linux driver uses only the retained Python QA image, not Claude.
Root LICENSE and AGENTS.md owner changes were neither modified nor staged.
