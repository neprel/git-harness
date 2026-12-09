# Pure-data source correctness finding — independent disposition requested

ONE executed ordinary control, original View.pump + existing Renderer, no Native.
Single synthetic chunk: clear/home, ASCII AB, DSR6n, explicit CUP10,20, ASCII Z.
At query: row1,column3; after chunk: row10,column21. Original pump sends actual
ESC[10;21R, not correct-at-query ESC[1;3R. Its recorded calls are feed entire
actual one-read chunk then one cursor query returning zero-based(20,9). Thus an
existing fixture transport source-correctness bug is independently reproducible.
No new emulator, injected Native input, polling race, delay or deadline.

Correctness assertion1FAILED/0.18s, one standalone unit-marker warning. Initial
pytest collection failed to resolve works/tests; explicit test-only works import
path fixed before the control executed; initial raw log/XML retained. Original
source unchangedSHA8e68811dd7f1711af7acaf15ff8ab28f88f59e438717253103f842c96e792205.
Use actual test script/log/XML/input.bin/reply.bin/frame.txt/result.json; no green
result or implementation patch is claimed. Socket pair provides original pump
read/write descriptors; Native-launching View.__init__ is bypassed. status0 omits
only unrelated waitpid because no child exists. Existing Renderer uses cat-only
private tmux pane. Observers record calls, do not change feed or cursor behavior.

Manager expressly removed his actual-historical-DSR-present prerequisite for this
pure-data source check. Original phase1 DSR count remains UNAVAILABLE; original
Native/hosted cause, actual input buffer and historical paint interleaving remain
UNPROVED. Synthetic bytes do not reconstruct missing historical PTY output.
Previous DSR-CAPTURE-LIMIT.md/JSON are historical pre-control qualification;
their missing raw-stream limit still holds, while this later source control DID
execute under separate manager authorization. No Native retry and no source/
log-sink/empty-input-oracle change. Product-vs-fixture disposition/independent
review must precede any correction.
