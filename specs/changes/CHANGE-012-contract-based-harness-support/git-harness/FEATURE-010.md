# Pi integration

## R1 - Native integration

Use project-local .pi/extensions/git-harness.ts. Verify extension discovery at actual launch directory; document symlink or explicit extension loading for nested roles. Use session_start/session_shutdown, distinguish reload from quit and replacement. Obtain ID from session manager and native file path if needed for resume. Resume with `pi --session ID` or verified native file argument. Implement local Unix socket inside extension (no extra daemon) with restrictive directory/socket permissions, bounded framed requests and expected agent_id validation. Use documented sendUserMessage followUp with prompt expansion disabled where supported. Return accepted only after successful admission. Probe without inference. Publish socket endpoint during init, close owned socket on shutdown; preserve owner during verified reload or explicitly stop/recreate triggers. Read/write native JSONL tree via reference adapter or SDK; retain active branch and report omissions. Test idle/busy delivery, lifecycle, socket reuse, nested discovery and resume. Do not claim Windows socket support until tested.

## R2 - Acceptance

Record exact tested harness version, OS, supported features, commands and reproducible evidence. Use sanitized fixtures and isolated native sessions. Test register, check, message, run, stop and history import/export. Fail closed when identity, liveness or delivery safety cannot be established. Document unsupported features; do not advertise unverified behavior.
### Accepted implementation scope

TASK-014 and TASK-028 retain historical configured native evidence. Current
acceptance verifies the latest published Pi release on the required OSes; the
historically tested package release, Node/entry hashes and module counts are not
runtime allowlists. Preserve actual package/entry routing, extension/session
identity and the existing admission/lifecycle/history contracts. Unsupported safe
tmux submission remains an explicit limitation.

Native sendUserMessage is asynchronous/void. Successful local invocation returns
UNCERTAIN (exit5), never a fabricated acceptance receipt, and forbids automatic
retry or fallback. Actual idle/busy receiving turns are verified with fixed mocks.
Same-SID reload preserves owner/label/workers and replaces its owned endpoint;
this does not authorize different-SID live replacement by optional activation.

Native import, receiving prior context/new turn, canonical suffix/source/no-op
reconciliation, original-owner normal shutdown and final cursor are independently
verified. Capture validated backend identity in Pi's existing opaque history
context for required former-writer checks; absent legacy evidence stays unknown.
Ownerless/unbound history reads may normalize their locator from fully validated
unchanged captured origin; bound/current and other operations retain strict
identity checks. Exact absent ended-source history can restore from canonical
storage; endpoint loss alone is not missing history. Preserve all cursor/prefix,
known replacement, optional probe-selection and configured-file association checks.

Current-runtime reusable native tests are in works/tests/native/test_pi.py.
Accepted evidence covers scoped adapter behavior, not the twenty cross-harness
routes, hosted gates or release acceptance (TASK-015/018/016).

## R3 - Package boundary

Implement the common Harness interface in harnesses/pi/adapter.py. Keep native discovery, probe, launch, delivery, history read/write and configuration inside this package. Include extension.ts and any required harness-specific helper resources in the same package. Use the common portable event model. Do not modify the common services to handle this harness. Verify that the wheel contains the resources and the configure method installs them at the native paths specified above.
