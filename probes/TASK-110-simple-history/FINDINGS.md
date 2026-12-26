# Controlled collection performance

Run from `works/`:

```sh
uv run python ../probes/TASK-110-simple-history/performance.py
```

The reproducer generates isolated Claude-shaped JSONL, uses the actual owning file codec and common collector, and removes its temporary files. It uses no Native client, model, credentials or owner profile. An owned Python echo child measures process responsiveness while the parent collects. Logical byte counts cover transcript reads and common segment reads; they are not physical disk throughput.

Observed on this macOS ARM64 workspace after the serialized cache-publication and captured-coordinate checks. The final measurement uses the same generated inputs/method, with no concurrent test run:

| 10,000 initial events | Elapsed seconds | Parent CPU seconds | Native/common body bytes read |
| --- | ---: | ---: | ---: |
| Startup | 2.0993 | 2.0984 | 9,899,966 / 7,863,890 |
| Five unchanged opportunities | 0.0520 | 0.0521 | 0 / 0 |
| Append one pair | 1.4550 | 1.4554 | 9,902,018 / 7,865,465 |
| Catch up 1,000 events | 1.6751 | 1.6758 | 10,928,018 / 8,652,965 |
| Three unchanged opportunities afterward | 0.0331 | 0.0331 | 0 / 0 |

The result contains exactly 11,002 events across 34 ordinary segments, with both runtime families absent. The echo child completed 302 round trips; maximum observed latency was 0.0184 seconds. A 100-event start took0.0232s; five unchanged opportunities took0.0125s with zero body reads. The same append/catch-up procedure ended with1,102 events, four segments and both runtime families absent. No timing quota is asserted.

The first measurement with only owning decode and common scan caching still spent about 0.33 seconds CPU per unchanged large-source opportunity revalidating and unioning identical tuples. The final delta reuses already validated immutable input only when the owning observation, exact source/import identity and saved-history stat observation all remain unchanged. Common-file or import-map changes invalidate that reuse. The first probe invocation referenced the wrong result count attribute and failed before measurement; the corrected reproducible script uses `added_count`.

This covers generated file collection and an owned Python process only. Actual client UI, SQLite scale, both operating systems, package and release qualification remain separate. Owning controls cover actual SQLite WAL invalidation and Pi SDK leaf changes without a file change; neither may be inferred solely from this timing table.

R1 found that an observation captured after publication unlock could bind another writer's unvalidated common bytes to an older result. The causal unlock-interleaving failed before correction. Cache comparison and publication now bind the actual union under the existing short lock; the same interleaving refuses the conflicting identity on the next read. The table was remeasured after that source correction, without changing input size or method.

A later causal check changed the supplied source context or path while an owning reader returned the same immutable prior result. The Core shortcut had preceded coordinate validation, so both controls failed. The shortcut now follows existing DTO/SID/cwd/owning-normalized-coordinate checks; it still skips the unchanged event union. Both changed-coordinate cases refuse without changing descriptor/common data, and the final measurement above retains zero-body-read unchanged opportunities.
