# Private worker process barrier before canonical read — developer/1

Original bd1ff01d/wholeFAIL unchanged. Productae39af68/4e3 source independently
accepted25bffba0 (122focused/full3047/Ruff); no product change for observer failure.
Private wait_workers_ended now polls only exact original PID/birth death and empty
worker records, <=5s. Only AFTER that positive barrier does canonical_events read
history. A worker performs finish sync before its CLI exits, so own-record closure
alone is insufficient. No transaction exception catch, recovery/mutation or
suppression is added; persistent final journal still fails snapshot normally.

Two offline tests PASS: actual child HistoryStore writer is paused after genuine
journal publication; snapshot demonstrably raises needsrecovery while child alive;
barrier's wait releases writer normally, waits actual PID completion, then final
snapshot succeeds with exact controlled event. No live canonical read is allowed.
Second control proves empty records with live original PID never counts as exit.
Host first test collection lacked works-only processes fixture; fixed to standalone
bounded subprocess context. No Native launch in either test.

Final corrected manifest9e9ebb27678ad3e6e329544e69e9a8968b9787fe7c2b8643b800834cd1bc7c1d
(533inputs), unchanged4e3wheel;481focusedLinux/sharedinstalledchecker/actualfrozen
loader Native0prep PASS, containerremoved/absence. ONE fresh correctedoutput
45/60/85/MAIN2+known847Btitle under9b39973a. Actual directNative normalexit followed
by two longinterval originalworkers finalsync/ownexit remains objective, not yet
accepted. Whole026/no-workerEnd/Stopcheckpoint/successorrace/tools remain open.
