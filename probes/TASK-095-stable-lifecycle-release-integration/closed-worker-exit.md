# Closed worker publication is not process exit

Source 989478e124691fb63349c09eb6179019cdf08a64 atop Pi TEST correction c1b0c1d2. This is an owned-Python causal control, not the captured Mac cause.

worker() publishes state=closed before releasing its equivalence lease, attempting record removal, and returning from its process. worker_status reports that record stale before process inspection. stop_workers previously removed it and reported success even when its captured local PID/birth was still alive. The real-child refusal control was RED: expected worker_stop_failed was not raised. The existing same-process closed-context test also demonstrates that closed publication and process exit are distinct.

The correction waits for that exact local closed process within the existing overall stop deadline, without another signal. Only successful completion permits removal; timeout/access uncertainty preserves the record and existing failure. Foreign-boot and reused-PID records remain removable without waiting or signalling the unrelated live process; original-owner checks remain. Existing worker_status classification is unchanged.

Owning controls cover a real child released normally when wait begins, a held child refusing at the original budget, later successful cleanup after positive exit, inaccessible birth, foreign boot and reused PID. Worker/worker-GC/worker-session modules: 113 passed; saved-definition/command modules: 72 passed. Ruff two paths passed. Broader lifecycle checks, current runtime packages and actual Native changed-property qualification remain pending. No Native executed for this correction, no existing Mac assertion weakened, and no claimed AG or Claude-MCP cause.
