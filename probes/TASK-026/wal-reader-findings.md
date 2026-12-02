# Complete WAL backup reader correction (offline only)

Product decode now accepts complete SQLite WAL backups by normalizing only
bytes18/19 from0202 to0101 on its local immutable input copy before deserialize.
It never changes the caller's bytes/native DB/WAL file or replays a missing WAL.
The input contract requires a complete coherent SQLite backup, not a raw live
main file whose committed pages remain in a separate WAL. Unknown/mixed header
versions and non-SQLite input refuse; schema/integrity/identity/prefix guards
remain unchanged. FORMAT staysv2: row-based prefix and event projection do not
change; old WAL snapshots previously failed before any checkpoint.

SQLite's [official deserialize documentation](https://www.sqlite.org/c3ref/deserialize.html)
describes this exact limitation/workaround. A real offline SQLite regression
creates a file-backed candidate, enables WAL, commits a Unicode update into the
WAL, backs up to memory and serializes. Unnormalized deserialize actually raises
SQLITE_CANTOPEN on integrity_check; corrected decode returns that committed
Unicode text and the same native cursor as a rollback-header copy. Source DB,
WAL and original byte buffer are verified unchanged. This is not a fabricated
header-only failure or claim to recover missing WAL pages.

Additional regressions reject unknown/mixed versions and retain the actual
sqlite3.Error cause plus its static SQLite result name in HistoryConflict.
Memory SQLite connections now close explicitly, including schema candidate and
writer construction; context-manager transaction exit alone did not close them.
The private native witness helper now also reports the two numeric backup header
versions on success/conflict, with existing static reason/all-column facts.

This does NOT retroactively prove the header or precise cause in the removed
[busy-only native backup](busy-only-results.md). Its accepted busy admission,
Unicode receiving turn and full first-row prefix remain independently qualified
in1699bc62; its product codec/wholeprobeFAIL remain unchanged. No old101 body
bytes are available to decode and no detector-only native rerun is proposed.
Actual header/101 product witness can join a remaining meaningful integration/
history gate. No current Native execution scope.

From works/:

```
uv run --locked pytest --no-cov -o addopts='' -q tests/unit/test_antigravity_history.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_delivery.py ../probes/TASK-026/test_busy_only_preparation.py
uv build --no-sources --out-dir /tmp/task026-wal-reader-dist
```

81focused Mac/Linux ARM PASS (37history/20client/13receipt/11fixture), Ruff check/
format PASS. [Manifest](wal-reader-manifest.json) SHA
`ec8482178c5044b7780fd5384bafecbada7ae170b91c43ba1e00240074c41550`;
194inputs verified,190prior unchanged/four known code/test/helper revisions.
[Linux ledger](wal-reader-linux.json): Native0/binary absent/QA removal+absence
verified. Normal build and [package check](wal-reader-package.json) PASS:
wheel`dda5d8411f3fa54c8a71292f324b1ed0d1127a7d5c97adcc1e5f130b0fa4ba80`,
sdist`f93d7b0e520b58cd9c2b60db67185017ed3257a17d68b1aa1afbce40d5be2f98`.
All four private modules match source in wheel/sdist; direct exact-wheel import
verified/tests-probes excluded. No unchanged full-suite/native replay.

Original source review next. Private/unregistered component, no new capability
or native writer/complete adapter claim. TASK-026 incomplete/015held/018open;
root owner LICENSE/AGENTS edits and earlier source/raw failures preserved.

## Independent offline reader checkpoint review — reviewer/1

Qualified0ba2ef9b source correction accepted, not whole TASK-026/native witness.
Independent81focused/Ruff check-format PASS, including real fileWAL/committed
Unicode/backup0202/actualSQLITE_CANTOPEN control. Tests verify source DB/WAL and
caller bytes unchanged, equivalent row cursor after input-copy normalization,
unknown/mixed-version refusal and SQLite cause/result preservation. This matches
the independently reproduced lead and official SQLite guidance already reviewed.

Reviewed implementation: only complete backup input is accepted; live main file
without WAL pages is explicitly outside contract. Only local bytes18/19 copy is
normalized for0202; original file/buffer is never written. Header/schema/integrity/
identity/rowprefix guards remain; private formatv2/event identity unchanged.
Explicit connection closing removes the previous memory connection lifetime issue.
Content-free result diagnostics and numeric backup-header facts are appropriate.

Verified194currentinputhashes/190unchanged+4known revisions, exact package hashes/
4module source bytes/direct exactwheel import PASS. Linux preparation container
independently absent, reviewerNative0/no product edits. No unchanged native/full
suite replay or dependency changes.

Actual archived busy-only snapshot/header is unavailable; no claim this fix proves
its precise cause or decodes its hash-only101 body. Previous rawFAIL and qualified
native busy Unicode receiving turn/prefix facts remain intact. Obtain actual
header/codec101 witness in a remaining meaningful integration/history gate, with
concrete focused review/scope; no detector-only rerun is authorized here.
Private unregistered component only/026incomplete/015held/018open.
