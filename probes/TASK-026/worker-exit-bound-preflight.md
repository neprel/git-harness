# Positive original-child Native exec barrier — developer/1

Productae39af68/4e3 unchanged/accepted25bffba0. Original7edd0265 binding FAIL
and bd1ff01d observer FAIL remain immutable. Private direct Native startup now
waits<=3s for same PID/birth actual executable and cwd before owner publication/
keyboard input. It uses a fresh psutil.Process on each observation: exe() can be
cached on a Process object across an exec transition. Child exit, changed birth,
wrong exe/cwd or timeout refuse. This does not guess Native identity from a forked
PID or widen product discovery. Parent and terminal process modes stay unchanged.

Five standalone offline tests PASS: real delayedexec samePID into /bin/sleep,
wrong-cwd timeout and changed-birth refusal; real concurrent HistoryStore pending
journal+actualPID exit barrier; livePID/emptyrecords negative. Only test-owned
ordinary helper processes execute on host; pinnedNativeartifact remainsdataonly.
Final LinuxNative0 preparation484focused/actualfrozenloader/sharedinstalled109
checker PASS/no Nativebinarycopied/containerremoval+absence. Newmanifest
4c8e2337b178e9eb8bd17a094d6324e1b2624b5e433633c89306dce0e03e775b/533inputs.
Same4e3wheel; no fullportable/build replay needed for private-only correction.

ONE fresh worker-exit-bound-native-result45/60/85/MAIN2+known847Btitle under
9b39973a. Same directNative normalexit +2onehourworkers/native4/automaticcanonical4
objective; waitbothoriginalPIDbirthended+records0 BEFOREfinalsnapshot. No pending
journal suppression, automatic recovery, product change, uncertain resend or
whole-task/no-workerEnd/successor acceptance. Raw failures remain available.
