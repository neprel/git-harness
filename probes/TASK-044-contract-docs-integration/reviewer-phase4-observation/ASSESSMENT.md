# TASK-044 phase4 registered observation assessment

Reviewer reviewer/1. Exact source04e33dfa/image94b263de, task scripts manifest
eefb77e62d891dcd2bf5bd34bd85f73b47d6fff32ffa33613b4f12ab5b6a00ab.
Reviewed phase4-capture/RESULTS.md, selection-analysis.json and actual selected
artifacts. No task acceptance/transition; native-field amendment200f9b8b remains
pending owner approval and is not implemented by this review.

## Verdict and precise boundary

This operation demonstrates requested-session registration and intact prior
conversation, not successful new-turn continuation or a passing cycle. No
product correction is demonstrated. The earlier not-found cause remains unknown:
this observation did not reproduce it. No reason exists to guess a SID/HOME/cwd
routing fix or treat physical database hash changes as conversation corruption.

The concrete remaining boundary is Native project validity for the imported
conversation. The existing writer puts literal default-cli-project in root
metadata and summary project_id while setting the actual launch workspace URI.
Those values are consistent with each other and a historical Native1.5.20
reference. Neither that historical fixture nor the current correct URI proves
Native1.5.26 has a valid project association for this SID in this private HOME.
The retained frame explicitly says Invalid Project / project no longer valid /
use fork. No phase4 turn was attempted, so actual request failure is not proved;
registration alone is equally insufficient to claim a usable receiving session.

Minimum missing fact: the selected Native project's actual valid association
(or precise existing project-validation failure) for this SID, profile and cwd.
Current selected DB/summary/cache/receipt do not contain evidence that establishes
that project validity. Native-home settings changed, but their hashes/shapes do
not identify the change. Do not claim a particular setting or field is the cause.
Use only already authorized existing controlled data/source/helpers to inspect
that association if available; report its absence before any new Native/API or
scope change. No fork, new backend, config mutation, synthetic project ID,
field omission or automatic retry is justified by this review. FEATURE-012 R4
already requires complete resume state plus a completed receiving turn; no new
product requirement is needed to keep this boundary open.

## Independently verified evidence

- All86 observation evidence hash/size records verified. Selected actual launch
  SID8809b8ba-a47e-40ac-a5b5-0cbd2f820561 matches registered SID. Client/cwd/HOME/
  settings/target flags true; saved origin agrees, no pending candidate. Native
  PID774/birth1796738900.84, home and cwd match requested origin. There is no
  requested-SID not-found/init failure in this operation.
- Independently decoded before-native/registered/cleanup conversation backups
  through existing history.decode: same8 complete PortableEvents at all stages.
  Compared every ordered row of all7 tables in readonly memory copies: identical,
  including8steps and unchanged trajectory metadata. Physical/backup byte hashes
  may differ without changed logical rows. Raw snapshots preserved unchanged.
- All selected receipts match SID/client/target/cwd. Each summary/cache selected
  key matches SID and cache payload equals same-stage summary.pb. Workspace URI
  matches actual cwd and project_id remains default-cli-project across stages.
  Registered and cleanup summary hashd89455cf matches, payload365bytes vs399
  prelaunch. Field number/type pairs remain the same. Details in checks.json.
- Native normalizes summary preview to first line, clears title and changes
  timestamp representation/defaults. Conversation full multiline content remains
  unchanged. The task reader's exact-preview check raises ValueError at its
  summary_facts line80 AFTER retaining actual bytes. This is a probe limitation,
  not a product reader failure, unknown-field refusal, history loss or project
  validity proof. Smallest demonstrated diagnostic correction, if needed, is to
  report those optional display-metadata differences without rejecting the part;
  no Native rerun is needed just to remove this observer error. Product tolerance
  implementation still depends on approved amendment criteria.
- Original prefix0..3 receipts remain scoped closed/prefix/noop/normal0; phase4
  is deliberately stopped by ObservationComplete at verified registration before
  any user turn, and finalCodex phase5 never runs. Main[0,1,1,1,0,0]/auxall0 and
  no provider rejection support zero phase4 model request. Cached earlier
  invalid_registration is untagged, not a post-registration finding. Pytest1F/
  exit1 from diagnostic stop is neither native gate pass nor timed failure.

Source boundary: history.serialize_candidate root_metadata field18 and
selection.render root field18/summary project_id use default-cli-project;
write.write guards inactive publication and readback; foreground.route restores
saved HOME/cwd and supervise selects exact --conversation SID. No checked code
establishes a current Native project-validation result from these copied values.
Workspace selection metadata is not writer authority. Existing FEATURE-012 R4
and current internal cursor/prefix/admission requirements remain intact. Optional
preview/title/time observations cannot justify dropping required conversation
content, guessed recipients/projects, registration bypass or new-turn success.

All checks were offline on retained controlled artifacts with existing SQLite/
wire/history helpers. One host import setup error (no git_harness on no-project
path) preceded actual checks; corrected by existing works uv environment, no
Native execution. Zero reviewer native clients/dependencies/source/index/commit/
push/hosted/publication actions. LICENSE preserved. Taskwork/cycleincomplete;
prior failures and current diagnostic limits remain.
