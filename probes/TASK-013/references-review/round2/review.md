# TASK-013 shared reference correction assessment

Reviewer/1, 2026-11-28. Exact correction
`508f999aba4f840b8b2056c553c891c7713449ac`, finding `91bea32`.
**R1 resolved; no further correction requested for this scoped component.**

Resolver now requires not source.is_dir before filename/JSON inference.
Existing directories retain bounded regular-file candidate precedence, including
configured names. Absent configured FILE/JSON inference and the captured-context
implementation are unchanged. Inspected all three new ordinary directory cases:
project.json, role1/FILE1, and equal DIR/FILE state; they cover absent completion,
present registration with create=False/True and direct-first-file precedence.

Independent exact git archive at `/tmp/git-harness-review-TASK-013-references-r1`.
Unchanged original reproduction selects/read-validates the expected nested
regular file in both cases and both modes: [result](original-repro.log).
**179 session/activation/GC tests pass**, CPython3.13.0, Ruff/format pass.
[Commands](commands.json), [focused log](focused.log),
[source verification](verification.json). No new native/full/build campaign is
needed for this small directory classification correction. Prior1449 macOS/Linux/
build/package evidence stays qualified at3c8a108, not relabeled as this revision's
independent results.

Shared reference component follows the owner clarification; this verdict closes
its concrete R1, not full TASK-013 or public/native capability acceptance. Prior
native/witness evidence and limits remain unchanged. No product/spec edits,
new requirements, native resources or owner approval request. Task remains work/
incomplete with original reviewer. AGENTS.md/LICENSE and peer work preserved.
