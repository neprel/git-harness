# Positive watcher/timer operation timeout provenance

Source-only manager request after actual46907577260. Preserve its unchanged
completed-turn PASS proof (100ea597) and all previous failed runs. No new run or
diagnostic/schema change is proposed. Full delivery remains failed and TASK028
WORK/TASK016held.

FEATURE-001 R2 and R6 explicitly specify --timeout15s per transport operation
for target commands other than stop, including watcher and timer. FEATURE-004
R3 requires bounded availability/delivery, safe queue, no automatic resend after
uncertainty and normal cleanup. FEATURE-011/012/approved CHANGE-011 require these
actual functional scenarios; none establishes a3s positive-delivery SLA.

Both positive fixture literals --timeout3s originate b92cca98 (current-runtime
acceptance preparation): controller.py watcher880/timer918 at reviewed3e054dfc.
They are not the generated Native Stop3s, test-only observer hooks3s, private
status/completed-turn internal3s, public stop timeout or a negative timeout test.
CLI registration uses DEFAULTS.timeout (15s) for watcher/timer. Their execute
methods pass args.timeout to start_background and the foreground WorkerSession;
its check/send use that value. Adapter.send uses one inherited Budget for its
current-view validation, configured Native admission/model checks and final
current-view validation. A short positive fixture value constrains that complete
required path. Exact full hashes/owner/model/stale/uncertainty guards stay intact.

Minimum proposed correction: ONLY replace the two positive watcher/timer command
argument literals with DEFAULTS.timeout in the existing controller. Apply on both
OSes. Existing20s CLI startup wrapper already covers15s+5s; outer delivery120s/
capsule135s/runner315s stay unchanged. Do not reset/recompute case deadlines or
change interval8s/debounce200ms/maxwait1s/provider quotas/checkinterval/public
stop arguments/negative tests/hooks/internal callbacks/polling or assertions.
No required product change has been established; no product edit is proposed.
This follows the existing public default and existing positive message/history
fixture policy, not a new numeric latency requirement.

The passing checkpoint branch never reaches these two command lists: its
checkpoint_only path closes/breaks before watcher startup. Preserve its existing
actual pass; no checkpoint rerun is needed for this test-only branch correction.
The final complete suite still has to pass for full acceptance; this note does
not invent a new isolated diagnostic selector or silently skip acceptance.

## Existing two-batch facts and limits

Saved artifact contains exactly one bounded macos-antigravity.json. Private raw
job log has zero occurrences of watcher.log, batch:, the Native-send prefix,
send:unavailable or delivery_uncertain. The temporary watcher log and successful
controller report were not exported. No additional per-attempt timing, reason,
identity, child exit status or ordered watcher lines can be recovered from them.

WatchRuntime.tick prints each batch before session.send. A returned UNAVAILABLE
restores the pending batch and sets retry_at; WorkerSession.send raises
GitHarnessError delivery_uncertain when deliver returns UNCERTAIN, BEFORE the
normal send-status print, and the worker exits/cleans its lease. Existing summary
2batch prints/1returned unavailable/1terminal delivery_uncertain is consistent
with first definite non-delivery/restoration followed by the terminal uncertain
attempt. There is no evidence of an automatic send after uncertainty. The same
pending batch can be merged with later events, so no exact identical payload or
new event chronology is inferred from counts alone.

One Native unverified stage8/error8/startedFalse/reply0/expired record establishes
an attempt stopped before SEND. It is not bound by the exported summary to the
fatal uncertain attempt. A later successful Native send is silent and a later
post-admission current-view check can still return UNCERTAIN; other conservative
uncertainty paths also exist. No exact terminal branch or isolated hash cost is
claimed. Increasing only the test operation budget cannot change that required
classification: uncertainty must still fail and must not cause retry/fallback.

If authorized, verify the two positive argument values with the existing
controller/fake private actor path or targeted source controls, and byte/AST
reversal proving every other functional branch unchanged. Run existing affected
Agy/isolation/runner controls and original reviewer before manager's next scoped
actual delivery validation. No source edit/native/push/dispatch in this proposal.

## Authorized correction and executor verification

Manager approved exactly the two positive watcher/timer argument replacements
with DEFAULTS.timeout on both OSes. Reviewer independently confirms the norm and
qualified previous checkpoint PASS; no new owner gate/change document required.
Implemented only those two test argument substitutions; product bytes unchanged.

569 focused controls PASS11.14s (agy-positive-worker-controls.log); Ruff/format
controller PASS. Source control compares the entire controller text with100ea597
under exactly the two literal substitutions. Evaluating the existing two public
argument lists and parsing them with build_parser verifies actual positive
watcher/timer15s equals the public defaults; explicit1ms remains .001 for both.
No CLI execute/Native process or new test-only production bypass is involved.
Source check also confirms product, configuration, defaults, hooks, workflows,
runner, negative unit checks, other fixture bounds and both test-node assertions
unchanged. Results: agy-positive-worker-source-controls.json.

From works/:

```
PYTHONPATH=. uv run --locked python ../probes/TASK-028/check_agy_positive_worker_controls.py
uv run --locked pytest -o addopts= -q tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_ci_release.py
uv run --locked ruff check tests/native/antigravity/controller.py
uv run --locked ruff format --check tests/native/antigravity/controller.py
```

Original reviewer source consultation precedes manager-coordinated actual
validation. No product fix inferred, no checkpoint rerun performed, no Native/
push/dispatch/retry/new diagnostic. Prior completed-turn PASS and delivery FAIL
stay exact-source qualified; no assertion that15s makes delivery pass. Full
TASK028/all-five+cycle acceptance remains pending; TASK016held/LICENSEfac6 preserved.
