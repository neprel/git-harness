# TASK-037 independent acceptance

Reviewer/1, 2026-12-07. Accepted exact source ee52449f, submission277ca487.
All four acceptance criteria verified. Dependency TASK-036 remains accepted;
its permission coverage escape and actual failed CI are preserved separately.

Independent ordinary controls use real Linux local-volume filesystem paths
bound at /reports. Five source-sensitive controls and all four existing route
controls pass. [Reviewer original JSON/logs](reviewer-controls/) retained.

| Preparation | Directory owner | Observed result |
| --- | --- | --- |
| Exact9b baseline |1001,1002|0755, UID0 writer errno13/exit4 before and after mkdir |
| Exactee52449f |1001,1002|0755/errno13 before;0777/write0 after; requested7 stays7 |
| Exactee52449f |0|0755/write0 positive control;0777/write0 after;7 preserved |

Writer UID/GID0:0 and effective capability mask0000000000080400 are measured and
unchanged. No DAC_OVERRIDE is present. Directory-owner readback observes UID0
file0644 with final exit7 and can read it without added capabilities. Preparation
runs the actual selected workflow pre-create commands as the directory owner.
No Darwin shared-filesystem data is used for ownership/mode controls. The Linux
Docker daemon local-volume mountpoint provides the actual bind source. All owned
containers and volumes were removed, verified after replay; unrelated resources
were untouched. The ordinary payload replaces the native entrypoint, so no
coding client/inference is invoked.

The four prior route controls against exactee52449f retain success outer0/final0,
failure outer1/final7, missing-report outer1, and outer-TERM exit-15 with valid
host-visible incomplete before delayed cleanup. Incomplete has no success/count
fields. Original workflow cleanup runs before the probe emergency finally.
These remain a controlled signal/order model, not actual GitHub-signal proof.

Independent source checks: removing only chmod0777reports and its explanatory
comment recovers the entire exact9b workflow byte-for-byte. Docker create is
byte-identical; source/probe hashes match executor source-check.json and submitted
ee52449f. Thus container user/cap-drop/allowed caps/network/resource/security flags,
report path/artifact, matrix, normal writer, runtime/public interface/pins/deps,
cleanup and deadlines remain unchanged. The only permission edit targets the
existing public reports directory, without recursion or file-mode adjustment.
Bash -n passes. Git source diff --check passes. Ruff check/format of probe pass.

From works/: uv run --locked pytest tests/unit/test_ci_release.py
 tests/unit/test_release_ci_result.py tests/unit/test_native_isolation.py
 tests/unit/test_native_incomplete_report.py -q --no-cov:
221 passed in4.21s; [original output](reviewer-focused.log). Executor180-test log,
source proof, measured JSON and actionlint-unavailable qualification inspected.
No full-suite/coverage or successful hosted-CI claim.

Replay from works/ using the existing cached image:

```
uv run --locked python ../probes/TASK-037/permissions.py --owner 1001 --workflow-ref 9b942f89f7ecb79cf9bf9d2a26a4cd9f1907cda2 --expect-denied --output /tmp/task037-review-old.json
uv run --locked python ../probes/TASK-037/permissions.py --owner 1001 --workflow-ref ee52449f --output /tmp/task037-review-new.json
```

Repeat baseline owner1002, candidate1002 and candidate0. Existing TASK-036
reproducer supplies the four route controls with --workflow-ref ee52449f
--expect-visible and each mode. Original step hashes/flags are retained in
reviewer JSON. No test expiry or elapsed assertion added.

Historical CI UID/GID/mode was not measured and is not inferred. This correction
fixes the demonstrated permission condition; it does not identify historical
native hangs or guarantee all hosted cancellation modes. TASK-033 remains unmet;
current47830425859 Linux FAILED because of report writes despite12passing payload
summaries. Manager reported canceling the still-active Mac job; final API/report recovery
is pending at this acceptance. Cancellation is not a natural Mac failure. No reviewer product edit,
native client, hosted-CI dispatch or push. Owner LICENSE SHA256 remains
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
