# TASK-008 round 1 correction

Product correction `f817599bdb072bcf2c7820c1e14b15df065a389f` addresses the only
confirmed finding R1 in [review.md](../review.md). Original submission and review
results remain separate; no previous evidence is overwritten.

`HistoryWriter.checkpoint(..., initialize_source=True)` deliberately permits a
new first source only while canonical history has zero events. It can select an
empty newly started session before its first real event. All previous source
mappings, validated cursors and content-free losses remain intact. It does not
create synthetic events or native materializations. Default unmapped-source
rejection remains; the option rejects nonempty history and cannot bypass pending
imports, exact prior cursors or divergence checks. The flag is a strict boolean;
no serialized schema/default/CLI requirement changed. docs/history.md documents
this API and its intended empty-history orchestration use.

Seven regression cases cover omitted-only A -> deliberate empty B -> B's first
real event, retained old cursor/loss mapping, default/unrelated-cursor rejection,
nonempty source replacement for both existing/unmapped sources, pending intent
preservation and invalid explicit flag types. The previous source cannot extend
its older boundary after B contributes real content.

From works/, reproduce the focused correction with:

```sh
uv run --locked pytest tests/unit/test_history_store.py --no-cov
```

[verification.json](verification.json) records macOS Python 3.12.13: 562 portable
passes, zero skips, one native deselection; combined coverage 92.62%, actual branch
coverage 86.19%. Ruff/format/workflow lint and whitespace checks pass. Wheel/sdist
builds, source/wheel equality and all 23 clean distribution checks pass.
[portable.log](portable.log), [build.log](build.log) and
[distribution.log](distribution.log) retain results.

Actual pinned-image Docker Linux aarch64 Python 3.12.12 passes the same 562 tests
and 113 focused history tests. Combined coverage is 92.53%; actual branch coverage
86.06%; Ruff passes. [linux-verification.json](linux-verification.json) records
exact correction/snapshot hash, runtime/image, empty mounts and disconnected test
network. Container removal is confirmed. Commands and concise coverage/logs are
beside it. Reproduce from works/ with
`uv run --locked python ../probes/TASK-008/round2/linux-verify.py`.

No TASK-006 product work was started. No new dependency, native parser, inference,
agent/thread, publication or root LICENSE change. TASK-018 and native acceptance
remain open. Return to original reviewer/1 for independent acceptance.
