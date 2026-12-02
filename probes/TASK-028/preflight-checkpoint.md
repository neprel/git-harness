# TASK-028 first macOS checkpoint — developer/1

Python/data-only preflight, not native parity acceptance. Existing
_native-foundation.yml gains direct workflow_dispatch for one standard free
macos-15-intel job. Its existing reusable Linux foundation path is unchanged for
CI/PR/tag and manual Release callers. Both workflow name and event distinguish
the direct call; a reused Release workflow_dispatch does not skip Linux gates.
Five caller/event controls verify this distinction. No new workflow/framework
or public command is introduced.

The job syncs existing locked dev dependencies, provisions Node22.19.0 as checked
data with existing --node-only and the official Darwin x64 archive hash, then
uses the existing sandbox-exec Python --isolation-only path. No Node/native client
is invoked. Only OS/CPU/release, loopback and child-denial results are uploaded.
Missing report is an error; failed denial exits4 with no successful report.
Existing network denial/child check and Linux syscall audit are unchanged.

[81 focused controls](macos-preflight-controls.log) PASS1.06s, Ruff3/format and
existing workflow lint pass. [Details/source hashes](macos-preflight-controls.json).
[Actual local Python-only OS control](local-python-isolation.json) passes on
Darwin24.6.0/ARM64: loopback connected; IPv4/IPv6/DNS child attempts EPERM. This
is not hosted Intel or native client evidence. No local full suite, harness,
image/build, push or dispatch occurred.

After original exact-source review, manager coordinates one push and ONE direct
_native-foundation.yml dispatch. A main push still triggers normal existing CI;
that remains a distinct run, not the Python-only dispatch. Record exact accepted
head/event/workflow/run/OS/CPU/report and any unavailable facility without retry
or silently switching to unconfined clients. Real native Mac scenarios follow
under the approved task only after actual isolation is established. TASK-016
manual release remains held; TASK-028 implementation criteria remain incomplete.
