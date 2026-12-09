# Exact interactive-diagnostic implementation review request

Please independently verify approved98ce29f4 on final439-file54cf8751 candidate,
patch6bab7d0d/exact11paths85c0554f; full hashes in source/checks/inventory.
This implements the approved PRODUCT contexts, not the retired outer-only test
capture. No specification change, Native execution, self-review or lifecycle move.

Inspect common diagnostics.py, Core run and validated Claude helper placements:
same resolved target path including env/customfile, before preparation/helper
Native spawn, append/private/readable, no Nativefd2/guardargv/identity change.
Review local stream's deferred write/flush/close errors across preparation,
lifetime and finalization; preserve original operation/cleanup/nonzero/other
startup exceptions, no fallbackTTY/buffering/retry/filter. Opening failure1/path
must prevent that operation/child. Ordinary run --print/other CLI stderr unchanged.
Session change only extracts exact existing runtime directory setup for reuse;
mutation-lock/proof behavior unchanged. Ensure product imports no test helper.

Review ordinary proof limitations: actual Core CLI + separate helper-main exec
uses an explicit Python standin supervise; original direct/child OSfd2 is realPTY.
Guarded invocation arrays/ENTRY unchanged and existing guarded rejection tests
retained; no new native-client run claimed. Original DSR/input/history/owner/mode
assertions remain. Validate targetedresource correction111→112 is ownpackage only,
retaining fullresource/origin/hash validation, not Native harness schema gates.

Final raw5286P/18deselected/77warnings119.09s/coverage90.99%/branch85.77722946774762,
Ruff345/reqmap/collect18/whitespace pass; all439disk hashes verified. New common
module/tests/docs are in exactinventory. Check RESULTS/checks plus immutable
prefixed failed snapshot for concrete resource-count correction and earlier
focused test setup fixes. Retired outerfixture evidence remains unchanged.

After review manager coordinates required fresh Native/hosted scenarios and
retains accessible diagnostic files. Local ordinary green/TUI absence is not
native/hosted acceptance or historical-cause proof. No code/index/native changes
or further broad repeat requested absent concrete findings. Task remains work.
