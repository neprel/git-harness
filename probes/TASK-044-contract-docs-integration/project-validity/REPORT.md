# Invalid Project: initialized-profile fixture gap

The narrow read-only investigation establishes a concrete prelaunch fixture gap:
`cycle_profiles.prepare` creates an Antigravity conversation/index/cache/settings
but no native project store. It labels this an initialized profile. Native-created
reference startup separately creates the default project file. These are
different preconditions; a conversation's matching SID/workspace URI does not
establish that its referenced project exists in Native's project store.

No new native process, model request, source/index edit, project/config mutation,
fork, backend or dependency was used in this investigation.

## Provenance

1. Current `works/tests/native/cycle_profiles.py:133` constructs a fresh private
   HOME, writes `.gemini/antigravity-cli/settings.json`, and calls
   `selection.publish_fresh` with one unrelated synthetic conversation. That
   helper publishes exactly conversation.db, conversation_summaries.db and
   jetbox_summaries_proto.pb. Neither preparation nor adapter configuration writes
   `.gemini/config/projects/default-cli-project.json` or the default-project cache.
   Before phase4, the other four clients do not run Antigravity initialization.
   The first Antigravity launch is exact-ID `--conversation`, not fresh startup.
2. Existing Native1.5.20 `probes/TASK-026/sidecar-config-result/network.trace`
   lines1064 onward shows default_project_id.txt missing, created, then a temporary
   default-cli-project.json created under `.gemini/config/projects`; Native later
   reads the completed JSON. Existing terms.json records project.go:78 creating
   project CLI Project/id default-cli-project at that exact private path.
   `provenance.json` retains only those unchanged source records, source hashes
   and selected log. This historical control is not a fresh1.5.26 execution proof.
3. [Official Projects documentation](https://antigravity.google/docs/projects/),
   accessed2026-12-08, states that CLI startup without project flags uses the
   default project and resume selects the conversation's associated project.
   A project includes folder configuration and scoped settings. Thus the default
   ID is documented, not a guessed replacement ID; normal resume does not mean
   selecting a new project for the imported conversation.
4. Exact current1.5.26 binary was copied from the existing image through a
   **never-started** metadata container, then the container was removed. Static
   bytes SHA256 f313f88961530f5fd133de30a2ae03dd490ef336ca379b00ebbacff88346eb53
   match the accepted client manifest. Bounded strings contain the exact retained
   warning, default_project_id.txt, default-cli-project and functions
   project.GetOrCreateDefaultProject, project.ReadProject,
   project.IsValidProjectID, backend.readLocalProject and
   entrypoints.resolveProject. `static-string-facts.json` and
   `project-symbols.txt` retain bounded string/symbol facts, not assembly or an
   SDK/source archive. These names **do not prove the warning's control flow**.

## Current failure boundary

The phase4 retained data names default-cli-project in the summary and conversation
root, with the actual workspace URI; Native loads the eight events and registers
the requested SID. Its existing frame nevertheless reports Invalid Project and
says the associated project is no longer valid. This is a local conversation
project-association warning, not a demonstrated cloud account/project billing
error: no phase4 model request occurred. No claim is made about an HTTP error.

The concrete violated fixture precondition is **native project initialization is
absent before the first resume**, despite a synthesized index satisfying the
adapter's initialized-profile check (currently only summary-DB existence).
Missing prelaunch project-store creation is source-proven. Postlaunch project
file presence/content was not exported; therefore a particular ReadProject error,
precise native branch, or whether1.5.26 synthesizes that file during resume cannot
be established from retained bytes/strings. Treat the missing project store as
the smallest supported preparation defect and candidate explanation, not a proven
sole cause of the displayed warning or the older not-found result.

## Smallest justified correction and scope boundary

Correct the fixture's false initialized-profile assumption by reusing the
existing ordinary Antigravity **native-initialized, inactive private profile**
preparation before publishing transferred history. Preserve the actual default
project that Native creates; then use the existing import/resume/new-turn checks.
Do not fabricate project JSON, alter conversation IDs, silently fork, guess a
different project or add a backend. Existing native fresh-run/import machinery
already distinguishes initialization from selection publication, so no generic
instrumentation framework is needed.

This is a proposal, not an implementation or execution authorization. It changes
the cycle fixture setup and entails a newly coordinated native initialization,
which the current read-only scope forbids. Manager must select that concrete
preparation scope before any source edit or native run. A current1.5.26 source
branch proof is unavailable from the allowed strings alone; obtaining it through
disassembly or additional capture would expand the present scope and is not
silently substituted here. No product metadata-policy patch is justified by the
task reader's preview comparison failure. Existing project configuration and
custom project associations must remain owner-controlled.

FEATURE012R4 still requires receiving-context/new-turn success; registration and
this diagnosis do not close TASK-044. Previous not-found failure remains intact
and unexplained. All original evidence and root LICENSE are preserved.
