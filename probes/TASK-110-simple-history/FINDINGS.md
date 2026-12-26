# Controlled collection performance

Run from `works/`:

```sh
uv run python ../probes/TASK-110-simple-history/performance.py
```

The reproducer generates isolated Claude-shaped JSONL, uses the actual owning file codec and common collector, and removes its temporary files. It uses no Native client, model, credentials or owner profile. An owned Python echo child measures process responsiveness while the parent collects. Logical byte counts cover transcript reads and common segment reads; they are not physical disk throughput.

Observed on this macOS ARM64 workspace with the authored TASK110 cache delta after f55f84d4:

| 10,000 initial events | Elapsed seconds | Parent CPU seconds | Native/common body bytes read |
| --- | ---: | ---: | ---: |
| Startup | 2.064 | 2.063 | 9,899,966 / 7,863,890 |
| Five unchanged opportunities | 0.041 | 0.041 | 0 / 0 |
| Append one pair | 1.408 | 1.409 | 9,902,018 / 7,865,465 |
| Catch up 1,000 events | 1.638 | 1.637 | 10,928,018 / 8,652,965 |
| Three unchanged opportunities afterward | 0.027 | 0.027 | 0 / 0 |

The result contains exactly 11,002 events across 34 ordinary segments, with both runtime families absent. The echo child completed 295 round trips; maximum observed latency was 0.0466 seconds. A 100-event start and the same append/catch-up procedure also passed, ending with 1,102 events. No timing quota is asserted.

The first measurement with only owning decode and common scan caching still spent about 0.33 seconds CPU per unchanged large-source opportunity revalidating and unioning identical tuples. The final delta reuses already validated immutable input only when the owning observation, exact source/import identity and saved-history stat observation all remain unchanged. Common-file or import-map changes invalidate that reuse. The first probe invocation referenced the wrong result count attribute and failed before measurement; the corrected reproducible script uses `added_count`.

This covers generated file collection and an owned Python process only. Actual client UI, SQLite scale, both operating systems, package and release qualification remain separate. Owning controls cover actual SQLite WAL invalidation and Pi SDK leaf changes without a file change; neither may be inferred solely from this timing table.
