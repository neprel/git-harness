# TASK-013 OpenCode findings

Started by developer/1 after final Claude checkpoint8395c5c and manager assignment.
Read current SPEC/TASK/FEATURE003/005/006/009 and TASK-001 source/protocol evidence.
All declared task dependencies are accepted. Keep pinned @opencode/cli2.0.23
separate from legacy opencode-ai and observed newer installed2.2.7. Existing
LinuxARM lock artifact is present, but current provisioning rejects this client
on ARM; no native execution or product change yet. Need official artifact/SRI
and plugin/API/source evidence before any native run or support claim.
Use official export/import, never native database writes. No public capability
or common-contract change, inference, user-state access or extra agents.
TASK-006/011/012/018 remain incomplete, owner LICENSE preserved.

## Initial source/artifact verification

Official npm metadata matches unchanged lock f89f1483... for root, LinuxARM and
Linuxx64 v2.0.23 records, URLs and SHA512. Actual ARM tarball SRI verified without
extraction/execution: `package/bin/opencode`, ELF64 little-endian machine183,
SHA256371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671.
Temporary archive removed; reproducible inspection script/manifest retained.
Reviewed session-migrate source fefb719... files hash-match TASK-001 manifest,
including MIT license and v2 converter; source copies retained under upstream/.

Official release v2.0.23 links commit0fd7e2829449b052abf0078666669302923d77af.
Current public docs are reference only; source/tag/native behavior must establish
exact-pin plugin/API compatibility. No installed newer2.2.7 or legacy schema use.
Before native execution request narrow LinuxARM provisioning selector for locked
@opencode/cli-linux-arm64/bin/opencode, no pin/Node/other-client/lock change.
Positive descendant syscall audit/external denial remains mandatory.

## First native run and trace payload counterexample

Provision product23e4660 passes38 focused/1082 portable tests. Actual ARM image
51c96e... has verified native hash/ELF and unchanged lock; setup executes no
client. No-client mandatory audit/IPv4/IPv6/DNS denial preflight passes.
`native-initial`: exact version and five help commands pass, but fixed run FAILS
strict audit on external DNS. Two local provider requests/no rejections do NOT
make an acceptance pass. Audit raises before stdout/stderr return, so those
particular run streams were not saved. Container removed.

Bun HTTP writes use sendto, whose ordinary strace buffers contained private
standalone Basic auth. Before committing, quoted sendto payloads were removed
from the saved failed trace; original SHA/transform recorded in trace-redaction.json.
Address metadata and failure remain unchanged; no credentials retained/committed.
No further native run until payload suppression is proved without suppressing
sockaddrs. Synthetic-only `audit-payload-control` failed because its prepended-s0 was
overridden by the foundation -s256; it does NOT establish -s0 semantics. No native invocation, no credentials in that synthetic
control; failed trace/result/removal retained. Next investigate bounded strings
plus streaming payload sanitizer that preserves socket address fields, with
positive/negative full-family syscall controls and fail-closed parsing.

Corrected effective-s0 control2 suppresses payload strings but abbreviates
sendmsg iov/sendmmsg array metadata; its limited pass is insufficient for native
reuse. Expanded control3 verifies additional IPv6 negatives, then fails its own
variable-shadowed source construction before external-sendmmsg/DNS checks.
Both are preserved as partial/invalid-oracle evidence. Control4 tests -v -s0
together, asserting full array/address/length metadata plus empty quoted buffers,
with all negative cases. No further native client was executed.

## Concrete zero-payload trace option proof (no sanitizer)

`audit-payload-control4` passes effective `-v -s 0`: complete message arrays and
zero quoted buffer bytes. Control5 adds connected/unconnected IPv4/IPv6 sendmsg/
sendmmsg, actual IPv6 sendmmsg external attempt, and checks EVERY non-address
quoted token is empty (first-byte leakage also fails). Control6 repeats complete
checks and records21 actual final-option argv prefixes plus exact straceSHA
0e69fa123b3d9732645ce1ac8c89819d100f83cdc9e52a80565d9ad8e7d8cf28.
Every effective invocation has -v and final-s0; neither option is shadowed.

Actual positive grandchild, loopback IPv4/IPv6 and full sockaddr/port/fd/length/
errno/PID evidence pass. Deliberate external connect/sendto/sendmsg/sendmmsg
both families and actual DNS are rejected. Missing, empty and malformed traces
refuse. Native client invocations remain zero in all six control attempts; all
containers removed. No sanitizer/parser, raw-network mode or allowlist change.
The first three limited/invalid attempts stay explicit; no unsupported universal
strace-platform claim. Current native image supports this exact simple option
route. Generic foundation adoption/native resumption awaits manager review of
this immutable proof.

Content-free pending-artifact credential scan passes; script/report retained.
Initial failed native trace has only payload redaction, with original SHA and
unchanged external-attempt status. No raw credential-bearing copy is retained.
Official strace.io manpage was inaccessible through web tool; no documentation
claim relies on that failed fetch. The effective-option native-tool controls
above provide the observed semantics.

## Approved generic foundation adoption

Manager approved only effective-v/-s0 with option/first-byte and later-external
batch regressions; no sanitizer, runtime/common guard or allowlist change.
Control7 verifies mixed sendmmsg first-loopback/later-external for IPv4/IPv6,
including actual partial return1; both later destinations remain decoded and
rejected.25 actual effective invocations are recorded.
`audit-foundation-options` overlays EXACT new test-foundation module SHA256
60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950
and uses a transparent trace-option recorder with NO option override. All
controls pass on this exact implementation; every actual argv contains exactly
one-v and one-s0. Synthetic-only, no native client, private container removed.
Product35c8e36 passes40 focused/1084 portable tests and Ruff/format. Native
resumption can now use verified no-payload foundation, same audit rules.
Manager receives independent TASK-018 infrastructure snapshot.

Source-qualified fixture-only offline setting for next native attempt:
ServerProcess at native release0fd7e282... explicitly maps
OPENCODE_DISABLE_MODELS_FETCH to ModelsDev.fetch=false. A fresh test profile will
set it without modifying the binary/catalog or impersonating remote responses.
Earlier external-DNS failed run remains failed. Next script native-initial2.py
embeds exact foundation source and requires actual provider-port trace plus
provider evidence; it is not yet executed at this checkpoint.
