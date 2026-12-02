# TASK-013 helper endpoint-loss correction review

Reviewer/1, 2026-11-28. Exact product
`51b352faf3fef5e368b0f50ffe6811e0e21874db`, correcting `6dd28dc` R1.
**R1 resolved; no further correction requested for this scoped component.**

Inspected the complete one-line product change: helper current/revoked replies
now require exact enrollment AND endpointCurrent, matching the external listener.
Missing/replaced endpoint yields unknown; it cannot grant callback cleanup as
revoked. No common rule, native/public interface, capability or user-stop change.

Independent unchanged regression uses the full actual TS module with only the
Solid scheduler shim and synthetic helper exchange, plus a real owned Unix
socket. This is local logic/transport evidence, not actual OpenCode support.
Bun1.4.4/macOSARM: current callback succeeds; missing/replaced endpoint yields
unknown and callback refusal. [Result](helper.log). Same fixture against exported
exact3ea7dcb fails the expected cleanup rejection, proving regression relevance:
[original control](old-helper.log). Temporary helper/socket files are cleaned.

Exact product exported to `/tmp/git-harness-review-TASK-013-witness-r1`.
Independent Python bridge/witness tests **8 pass** (CPython3.13.0), Ruff passes.
[Commands](commands.json), [focused log](focused.log),
[source/fixture hashes](verification.json).
No native, full-suite/build or packaging repetition was needed for this one-line
scoped correction. Prior3ea7dcb native directory/check/worker/dispose observations
remain qualified executor evidence; not relabeled as an independent corrected
native run. Full TASK-013/public wiring/send/history/reload/quit/races and the
separate smart-reference implementation remain outside this verdict.

Task stays work/incomplete. No native resources acquired; developer may continue
existing authorized scope. No product/spec edit or owner request by review.
Prior findings remain; AGENTS.md/LICENSE and peer changes preserved.
