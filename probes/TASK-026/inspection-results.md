# Offline inspection setup failure — Native0

The single manager-authorized inspection preparation used exact reviewed
manifest3e8961f1/image91ef/binary30fad8ef. Preserve inspection-result/driver.json
unchanged: before the capsule was invoked, `chmod 0700 /opt/task026/agy` failed
with Operation not permitted under the reviewed capability set. No native --help,
agentapi, TUI, hook, model or provider call occurred. `execution_attempts` is0.

All seven source hashes and the client hash were verified before copying. The
fresh container had no mounts and NetworkMode none; its actual image matched the
pin. Source extraction and data-file copy succeeded. The failed chmod prevented
the capsule/audit stage. No isolation/native prerequisite pass is inferred from
this setup attempt, and no client behavior was observed.

No /task026-evidence directory existed, so Docker export returned1. The driver
failure and command exits were retained on the host. Container removal returned0
and a later inspect confirmed absence. No source/profile/runtime or capability
change, automatic retry, extra native command or support claim follows.

Report this prerequisite to manager and original reviewer before a corrected
copy/ownership plan or another execution. Any correction must preserve the same
unprivileged/cap-drop model; do not silently add privileges or modify the image.

## Independent setup-result review — reviewer/1, 2026-11-30

Verified6f10e89 driver sequence against reviewed manifest3e8961f1: no capsule or
native entrypoint command was invoked, execution_attempts0. Copy succeeded but
chmod failed before audit/client startup; no help/TUI/provider/control/import
behavior is established. Export1 reflects absent evidence directory and is not
a client failure. Removal0 plus independent current Docker inspect confirms the
recorded container is absent. Original driver bytes retained unchanged.

This is a preparation ownership prerequisite, not a product/native finding.
A minimal tar data-member extraction using --no-same-owner and mode0700 is an
appropriate correction candidate under the same capability/image pin; verify
owner/mode/hash without executing the binary before corrected-plan review. No
added privileges, native retry or scope expansion is authorized by this review.
Return the exact corrected preparation/preflight to original reviewer and manager.
