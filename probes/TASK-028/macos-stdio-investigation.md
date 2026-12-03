# TASK-028 Mac stdio hierarchy source counterexample — developer/1

The [actual Codex failure](hosted-intel-codex/assessment.md) identifies only outer
expiry with no case report. Its cause remains unknown. The following ordinary
control demonstrates a concrete infrastructure issue without a native client.

From `works/` on Darwin:

```sh
uv run --locked python ../probes/TASK-028/check_macos_descendant_stdio.py
```

The actual current run_audited_client Mac path and Processes.close are used.
Only the network-policy check is stubbed for this network-free synthetic control;
no confinement result is claimed. The controlled root exits0 before capture,
while its known Python descendant holds stdout/stderr in a separate process group.
The source's communicate0.2 expires despite positive root death. Group TERM/KILL
cannot close the different group's descriptors; close retries communicate1 then3,
so a cleanup TimeoutExpired3 replaces the original0.2. Both before/after cleanup
root status is0, and the holder remains alive. The control then releases its
known holder and positively observes zero exit via Darwin kqueue. No PID/path,
native payload or environment is exported in [observations](macos-descendant-stdio-before.json).

The hierarchy has the same capture shape at both Mac levels: the audited
controller uses PIPE+communicate, and run_native's outer confined pytest uses
PIPE+communicate. Bounded root wait and inherited-descriptor EOF are separate
conditions. This counterexample does not prove which condition, actor, stage,
cleanup path or inner deadline occurred in47069871873.

Minimum proposed infrastructure scope: use private file-backed capture at those
two Mac boundaries, wait for the exact root with the existing timeout and retain
existing bounded group cleanup. Preserve captured bytes, return/exception semantics
and every caller's native known-actor/lifecycle assertions. Root status or this
capture control alone must never become native cleanup or compatibility proof.
Keep Linux capture, product/SDK guards, case oracles, quotas and all selected
timings unchanged. No process census or new actor/watcher framework is needed.

Also publish a content-free runner error report through the existing --report
destination when its generic exception handler returns4: exception type and
known selected timeout/scope only, with no invented case counts or stage. Preserve
the error and failure exit. This would retain evidence when pytest cannot return
its ordinary summary. Manager disposition/original source review is required
before implementation and any new native attempt; no historical-cause claim.
