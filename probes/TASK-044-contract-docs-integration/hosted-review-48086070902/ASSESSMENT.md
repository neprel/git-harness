# TASK-044 hosted CI run evidence

Reviewer/sole watcher reviewer/1. Assigned run
[48086070902](https://github.com/neprel/git-harness/actions/runs/48086070902),
exact HEAD e97752b20db9ff1bb9bed0c0b7f6f0aa3b7125b7,
product source70b6c1df65713230e84943736ad4b8aa6c4a88f5 / manifest63f000c1.

Verdict: hosted CI SUCCESS, all13 jobs success. Standard gh run watch
--exit-status completed0; stayed active with bounded waits through completion.
No failed job/step occurred. No retry/cancel/duplicate dispatch was performed.
Fresh hosted requirements previously pending in final-current local review now
have this exact-run passing evidence. Task closure/release/install/fleet startup
remain manager/owner decisions; task is not transitioned by this report.

## Actual hosted outcomes

| Gate | Actual retained result |
|---|---|
| Workflow lint | success |
| Native version jobs | Codex/Claude/OpenCode/Pi: all4success |
| Portable Linux Python3.11/3.12/3.13 | each5207tests,0failure/error/skip |
| Portable macOSIntel Python3.11/3.12/3.13 | each5219tests,0failure/error/skip |
| LinuxARM64 adapters | Codex1P,Claude3P,OpenCode4P,Pi1P,Antigravity2P |
| LinuxARM64 shared cycle |1P,exit0,no skip |
| macOSIntel adapters | Codex1P,Claude3P,OpenCode4P,Pi1P,Antigravity2P |
| macOSIntel shared cycle |1P,exit0,no skip |

All12 adapter/cycle reports have0failures/errors/skips and exit0. Portable branch
coverage85.6501–85.7041%, above required85%; summaries explicitly identify exact
run HEAD. Linux combined job completed6m2s; macOS combined job29m42s. Existing
workflow's distribution build/clean-install and sanitized-report steps succeeded
within all portable jobs. Native counts are existing selections and one cycle
per OS, not a native pair matrix or proof of unrelated modes.

Both cycle reports and per-client reports retain actual resolved latest versions:
Codex0.174.0,Claude2.1.337,OpenCode2.4.6,Pi1.8.0,Antigravity1.5.26. Exact native
executable/archive/lock hashes, official source URLs and Node artifact identity
remain in ORIGINAL downloaded JSON reports; final-evidence.json indexes them.
These are observed run artifacts, not new runtime release allowlists or public
documentation support tables. Existing workflow prepared clients afresh before
isolated execution; no reuse of the local derivative image is claimed.

## Independent checks and retention

Verified assigned final head/conclusion via GitHub run metadata, all13 job
conclusions and watch exit0. Independently checked436 product files at hosted
HEAD equal tested63f000c1 bytes. Parsed all downloaded original JSON reports:
22files across12 artifacts (6portable,4version,2native bundles). Verified exact
portable HEADs, zero failures/errors/skips, both native OS/CPU identities, exact
per-adapter counts and five-client cycle provenance. Every report's hash/size is
recorded in final-evidence.json; original final artifact API metadata is retained.
Raw watch.log, initial/final job metadata, watch-result and download receipts are
preserved. Artifact service metadata/digests are original GitHub facts; no claim
of recomputing a ZIP digest from extracted files. No raw secrets or user profile
were requested or exported. Reports use existing sanitization and controlled
execution with actual deny/audit assertions; success does not imply paid inference.

The uploaded artifacts are sanitized result summaries, not raw per-phase profiles
or reconstructed JUnit. Earlier LOCAL cycle raw-JUnit/detail-export limitation
remains unchanged and distinct; these fresh hosted results do not recover it or
prove old not-found/InvalidProject/exit failure sole causes. Owner native-field
amendment200f9b8b stays separate/pending and unimplemented by this tested source.
No additional native replay, new diagnostic machinery or product edits needed
for this watch. No reviewer source/index/staging/push/dispatch/publication/native
owner-host action. LICENSE preserved; task remains work pending manager action.
