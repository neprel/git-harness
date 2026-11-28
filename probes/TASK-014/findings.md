# Pi exact-pin investigation

Developer/1, TASK-014, 2026-11-28. Assigned after TASK-013 probe boundary b433be6.
Accepted dependencies001/004/009/010 verified. Source/metadata only so far; no
Pi install/execution, product/selector/lock/pin/dependency/common/capability edit.
Respect reviewer/1's request for no concurrent native experiments during its
independent TASK-013 replay. Earlier adapters remain incomplete and unsupported.

## Exact candidate and source provenance

Existing lock `abd97ba795f2589962f851fe2ae8071870b264fd51390c98e4f03113162aa0db`
selects @earendil-works/pi-coding-agent0.80.6. Official npm root metadata version,
tar URL and SRI match. Actual tarball SHA2562a77634640b2d86d90d24087bb67559ecf2366e0fb52a42c55eed416147da411
is SRI-verified before source-only reading. Metadata gitHead is
2b3fda9921b5590f285165287bd442a25817f17b, repository earendil-works/pi.
Exact GitHub tree/source blob hashes also verify that commit. This records npm
provenance and matching public source, not a local reproducible-build claim.
MIT root license, original packaged JS/types/docs and pinned session-migrate
MIT reference files are retained unchanged; manifests record URLs/hashes.

The CLI is architecture-independent Node JS, official bin dist/cli.js, SHA256
af302f231437eaf6f37691bce4b34234fcb626bcb5eb3910d4fc3f6519bf78ca.
It requires Node>=22.19.0, exactly satisfied by existing pin22.19.0. Proposed
Linux ARM selector is existing node_modules/.bin/pi, resolving to this entry,
as on x64. Six official nested/core/TUI/clipboard ARM+x64 metadata records match
the unchanged lock. The existing optional clipboard ARM GNU archive is also
SRI-verified; its native addon is ELF64 little-endian machine183. No addon is
loaded or executed. This is artifact feasibility, not working ARM/native support.
No selector change/native execution precedes separate manager approval.

Reproduce source-only checks from works/:
`uv run --locked python ../probes/TASK-014/verify-pin-source.py`, then
`uv run --locked python ../probes/TASK-014/fetch-exact-source.py`, then
`uv run --locked python ../probes/TASK-014/verify-arm-candidate.py`.
Do not confuse newer installed Pi1.6.1 observations with this exact candidate.

## Preliminary contracts and gaps (not native observations)

Exact source loader/runner implements assertActive/invalidate state, and Pi API
methods including sendUserMessage check that extension runtime before delegation.
Dispose invalidates the old runtime; official lifecycle docs distinguish startup,
reload, new, resume, fork and quit. This is a promising native stale-instance
seam, but timing, suspended callbacks, shutdown timeout, process/file writer
safety and same-ID replay still require actual isolated tests. Never infer an
external callback's epoch by reading the current registration.

A concrete admission gap needs investigation: public pi.sendUserMessage returns
void, and AgentSession's runtime binding invokes its async implementation with
catch-to-extension-error reporting. Awaiting that void result does not prove
queue admission. The underlying implementation disables prompt template/command
expansion itself and passes followUp to prompt; no nonexistent public expansion
option should be invented. Input extensions can asynchronously handle/transform
before queueing; successful synchronous invocation is not a receipt. Public
replacement-context helpers return promises, but they are documented for an
actual replacement session; do not replace/resume a session just to deliver.
No accepted result or fallback may follow an ambiguous admission.

Source discovery checks current cwd/.pi/extensions plus agentDir/extensions;
ancestor inheritance is not established. Exact native nested discovery and any
explicit link/-e instructions remain open. SessionManager exposes exact ID/file
and a version3 JSONL tree; active-branch selection/native resume and writer
ownership are not verified yet. Reuse pinned session-migrate code with its MIT
notice, preserve branches and report unsupported/native-private content losses.
