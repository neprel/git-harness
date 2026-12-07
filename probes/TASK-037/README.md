# TASK-037 Linux report-directory permission evidence

Developer/1. Source `ee52449f`. No native client, inference, new hosted CI or push.
Original reviewer acceptance is pending. This corrects a demonstrated report-write
condition, not a native harness bug or historical hang.

## Actual failure and limits

CI47830425859 exact9b942f89 Linux native job146667537179 failed although all six
payload summaries showed12passing native cases. Each final report write returned
Errno13 for /reports/native-acceptance-{case}.json and upload found no files.
Reviewer-owned /tmp/task033-review-ci-47830425859-linux-native.log was reused;
no duplicate fetch. Actual historical directory UID/GID/mode and writer identities
were not retained. Values below are controlled measurements, not reconstructed CI
facts. TASK-036 acceptance, source and original evidence remain unchanged; its
Darwin-hosted ordinary tests did not cover differing Linux filesystem ownership.

## Linux kernel permission reproduction

The existing cached image e969475ffb5e6d3f569f151df3be446a00e02873f714d9777d6b95260900735f
runs only ordinary Python/Bash. A uniquely owned local Docker volume supplies a
Linux daemon filesystem path; that path is bound at /reports. No test data is
stored on a Darwin shared-folder mount. Setup controls create directory ownership;
the measured writer uses the actual workflow Docker argument prefix, unchanged
UID/GID0:0 and effective capabilities0000000000080400 (no DAC_OVERRIDE).

Initial linux-owner*.json controls showed differing owners1001/1002 with0755
produce EACCES/exit4; directory owner chmod0777 permits write0 and preserves a
requested exit7. Root-owned0755 is a positive control and succeeds initially.
These initial controls tested the permission operation directly.

The final [reproducer](permissions.py) executes the REAL selected workflow's
pre-create preparation as that controlled directory owner. It reads frozen9b
with --workflow-ref or current corrected source without modifying a checkout.
The source-sensitive regression results are:

| Workflow preparation | Controlled directory owner | Before preparation | After preparation |
| --- | --- | --- | --- |
| frozen9b |1001 or1002|0755/EACCES|still0755/EACCES/exit4, no report |
| corrected |1001 or1002|0755/EACCES|0777/write0, requested7 remains7 |
| corrected |0|0755/write0|0777/write0, requested7 remains7 |

See old-workflow-owner*.json and workflow-owner*.json for actual UID/GID/mode,
capabilities, selected arguments and errno. The corrected controls also verify
that the directory-owner role can read the final UID0-owned0644 report without
capabilities; its contents retain exit7. This checks artifact-reader access as
well as report creation. Historical CI IDs/modes remain explicitly unmeasured.

All five final controls check auto-removal of their owned containers before
emergency finally cleanup, then remove their owned volumes. Final resource checks
found no task037 containers or volumes. Unrelated Docker resources are untouched.

## Smallest authorized source correction

Only chmod0777reports plus its explanatory comment is added after the existing
mkdir and before Docker create. It applies to that existing sanitized public
output directory only, not files recursively or any user configuration. Container
user, image, capabilities, network/cap-drop/security flags, report/artifact path,
normal writer, deadlines and cleanup are unchanged. [Source proof](source-check.json)
removes just this command/comment to recover the entire exact9b workflow. The
Docker create line is byte-identical and whole-step Bash syntax passes.

No product runtime/public interface/native pin/dependency changes. The run_native final writer still uses Path.write_text with no added user or
mode adjustment. Controlled file modes and owner readback were measured rather
than inferred.

## Retained report-route semantics

The existing TASK-036 ordinary reproducer was replayed unchanged against this
permission-corrected workflow. route-success.json retains outer0/final0;
route-failure.json retains outer1/final7; route-missing-report.json remains outer1;
route-outer-term.json exposes valid incomplete at the host snapshot while the
outer shell exits-15, before later cleanup. Incomplete has no success exit/count
fields. Each verifies original workflow-owned removal before probe emergency
cleanup. This remains a qualified outer-only-TERM model, not proof of GitHub's
historical signaling or in-container stub creation.

## Reproduction and verification

Run from repository works/ with locked uv and the existing cached image:

```
uv run --locked python ../probes/TASK-037/permissions.py --owner 1001 --workflow-ref 9b942f89f7ecb79cf9bf9d2a26a4cd9f1907cda2 --expect-denied --output /tmp/task037-old.json
uv run --locked python ../probes/TASK-037/permissions.py --owner 1001 --output /tmp/task037-new.json
```

Repeat controlled owner1002 and positive owner0 for the corrected source; no
native binaries are invoked. The owner helper is the modeled host-directory
owner, not a change to the actual writer's user or capabilities. There are no
functional wall-time assertions or added test deadlines.

[Focused verification](focused-verification.log):180 CI/release/isolation/progress
tests pass in3.45s with --no-cov. Probe Ruff/format, Bash syntax, source equivalence,
measured UID/mode readback and resource-removal checks pass. Local actionlint is
not installed/not run; no full-suite/coverage or successful hosted CI claim.
TASK-033 remains incomplete. Root LICENSE SHA256 is unchanged:
fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341.
