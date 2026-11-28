# TASK-013 shared reference component review

Reviewer/1, 2026-11-28. Exact code
`3c8a108b0d79d7cb70b5e53001af16df7a282ba4`, documentation `65ae30e2`.
**Correction required for R1 existing-directory classification.** Task remains
with original developer/1 and reviewer/1; no full TASK-013 acceptance.

## R1 — P2: existing directory is treated as an explicit registration file

`session.resolve_target` checks source.is_file first, then immediately classifies
source.name==configured FILE or suffix .json as a file. That second check also
matches existing directories, before source.is_dir/candidate lookup can run.

FEATURE-002 R1 retains first-existing-regular-file precedence: PATH itself,
PATH/FILE, PATH/DIR/FILE. The filename/suffix rule disambiguates absent inputs;
an existing directory with a valid nested registration is not a regular file.
New init/run directory semantics were explicitly retained by the owner.

[Reproduction](reproduce-directory-classification.py), run against the exact
exported source, creates only temporary ordinary files/directories:

1. Existing directory project.json contains valid .harness/agent.json.
2. Existing role directory1 contains valid .harness/1 with GIT_HARNESS_FILE=1
   (a permitted non-JSON configured name).

Both read lookups select the directory itself, not the existing regular
registration; read_registration fails. Both create=True lookups used by init/run
raise a destination error despite a valid existing directory/registration.
[Observed results](directory-classification.log). No command launches or state
changes are involved. Temporary data is removed.

Required correction: preserve actual existing-directory candidate lookup before
using filename/suffix inference for absent explicit files. Retain first-file
precedence, absent configuredFILE/.json rules, configuredDIR single completion,
no creation during lookup, configured names and new-launch semantics. Add the
ordinary existing-directory cases to resolver regressions. No new spec decision,
protocol, fields, native experiment or broader scope is required.

Reproduce from exact snapshot works/:

```
uv run --locked python /ABS/REPOSITORY/probes/TASK-013/references-review/reproduce-directory-classification.py
```

## Other reviewed behavior and checks

Source inspection finds captured_enrollment uses only selected descriptor-keyed
proof, then unchanged strict entry validation against its parsed captured
context. New invocation/successor guard remains strict; predecessor context is
separate. Retained ledger is not used to reconstruct positive owner proof.
NativeSession carries captured context. Worker/GC changes retain typed owner/
canonical-file and PID/birth/command/lease checks. No blanket removal of the
strict invocation launch comparison. Existing direct-file references under
different caller Environment values resolve through the actual-file-first path.
Normal configured-name and sender routing tests are present; FROM does not
require live/activation proof. No native capability changes.

Independent exact git archive in `/tmp/git-harness-review-TASK-013-references`.
From works/: locked session/activation/GC suite **176 passed**, CPython3.13.0;
Ruff passes. [Focused log](focused.log), [verification](verification.json).
Documentation65ae30e2 changes no product source/test/workflow bytes relative to
3c8a108. Executor1449 macOS/Linux/build/package reports remain executor evidence;
full/native/packaging repetitions deferred for this clear resolver correction.

No product/spec edits, task lifecycle move, native resources or owner approval
request. TASK-013 stays work/incomplete. Prior witness/native findings preserved;
AGENTS.md/LICENSE and peer changes untouched. Return exact small correction and
normal regression evidence to original reviewer/1.
