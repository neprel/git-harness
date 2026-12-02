# TASK-014 startup registration failure — source assessment

One replacement invocation f402c5e/1863b120 reaches one actual interactive Pi
TUI, normal session-only trust and exact installed extension loading. Core never
registers. Generic startup warning appears, readiness expires, own Node group is
force-killed/reaped and container removed. Zero provider requests/rejections,
no B, no timer. This is failed lifecycle evidence, not native acceptance.
Original setup failure remains separate. Both execution scopes are consumed.

installed-core-native-result-r1 includes full audit trace, private project/session
artifacts, controller/driver/provider reports and export/removal proof. The
installed91wheel files and corrected native pin checks pass. Existing positive
audit and child IPv4/IPv6/DNS controls run. Actual helper's rejection message is
content-free; the unique rejection cause was not recorded. Do not claim a
runtime-attested root cause from the generic warning.

Source-demonstrated blocker: exact retained npm cli.js:11 sets process.title to
APP_NAME before main(process.argv.slice(2)); config.js defaults APP_NAME to pi.
Node22.19 documentation says Linux/macOS title assignment replaces OS argv memory:
[official process.title documentation](https://nodejs.org/download/release/v22.19.0/docs/api/process.html#processtitle).
No Node/Pi/SDK launch is needed to establish that documented behavior. Current
Python native.verify requires at least two original OS arguments, derives entry
from arguments[1], then examines explicit extension flags. That original-argv
assumption is incompatible with the pinned CLI's documented title mutation.
Node's process.argv JavaScript array remains available to the pinned CLI itself,
as its subsequent main call proves. Context.hasUI is an official SDK context
property (retained extensions/types.d.ts and runner.js).

Proposed minimum private route for source assessment, not implemented yet:
capture only nonsensitive entry path, explicitly selected extension paths and
official hasUI in the installed extension's existing native-owned startup frame.
Do not capture/store full argv or possible API-key arguments. Bind to the actual
kernel parent PID/birth/UID/executable/pinned Node bytes and expected titled Pi
process, validate pinned CLI/package/installed extension bytes and configured
cwd-local or explicit resource route. SDK context supplies SDK facts; entry/title
alone must not become ownership authority. Preserve existing target/receipt,
SID/file/profile, stable readback and no-send/probe-start protections. No common
contract, history context store/schema, registry, broker, census or service.

Also retain a bounded content-free diagnostic stage/code from the owned helper
so another independent rejection is not hidden by the generic warning. Never
dump request bodies, argv/environment, paths or credentials in diagnostics.

Manager/original reviewer assess the existing native-parent proof route and
minimum private correction. No blanket acceptance of arbitrary titled Node and
no extra native launch, bypass or weakened common proof is authorized by this
source note. Source/fakes and concrete corrected preflight must precede another
separately scoped execution. Public capabilities and TASK-014 remain unclaimed.
