# Startup parent route: source assessment

Reviewer/1 assessed exact4ba6b89 proposal, retained pinned Pi source and current
native.verify. Source correction is necessary within existing TASK014 private
integration: cli.js sets process.title before main(process.argv.slice(2));
Node22.19 documents Linux title assignment overwriting OS argv memory.
[Official Node22.19 process.title](https://nodejs.org/download/release/v22.19.0/docs/api/process.html#processtitle).
Thus requiring original CLI path/flags from kernel-visible parent.cmdline cannot
support the pinned normal CLI as currently implemented. This source incompatibility
is established; generic result-r1 warning still does not uniquely attest its
runtime rejection predicate. No extra diagnostic native launch is needed here.

Minimum private frame carrying entry path and selected extension paths from the
installed extension's JS process.argv is consistent with the existing route.
Retain actual helper kernel parent PID/birth/UID/executable, pinned Node/CLI/package
and exact installed resource, cwd/profile/session checks, target and owner receipt,
stable recheck and current endpoint binding. SDK facts do not replace actual
parent identity; a titled Node alone must not become sufficient. No public/common
schema, registration store or new ownership authority is required.

One concrete correction to the proposed SDK fact: hasUI is insufficient for the
existing interactive TUI requirement. Pinned extensions/types.d.ts214 explicitly
states hasUI is true in both TUI and RPC modes; runner.hasUI only tests non-no-op
UI context. The same official context has mode: tui|rpc|json|print. Use the actual
ctx.mode===tui as the minimum mode discriminator (rather than hasUI alone), while
retaining selected resource route validation. This preserves the old interactive
check's intent without inventing a new product requirement or guard framework.

A bounded fixed helper stage/code is reasonable so subsequent startup failures
identify the failed phase; do not expose full argv/environment/request content or
unbounded exception text. No extra logging service or persistent state is needed.

This is source-route assessment, not implementation acceptance or native scope.
Return exact minimal correction and source/fake evidence for independent review,
then rebuilt installed artifact/frozen preflight before manager considers another
single existing objective. Failed bundles, pins, public admission uncertainty and
whole-task incompleteness remain. No reviewer product edits or native execution.
