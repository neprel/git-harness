---
id: CHANGE-020
title: Reduce macOS Python matrix and required runner allocations
status: applied
outcome: applied
base_revision: d3b21cc7a8070b92a7c48080dd97e1401c9d36e1
---
# Confirmed intent
Owner explicitly chose: consolidate jobs and test only Python3.12 onmacOS while retaining allthree Linux versions. Goal: reduce scarce hostedMac acquisitions without removing realmacOS/native qualification. Interpretation matches the preceding proposal: sevenrequiredjobs, twoMacallocations (portable3.12 +native3.12), threeLinuxportableversions, Linuxnative andlint. No additional OS/architecture, paid/selfhostedfallback or automaticretry framework.

# Contract
Modify only git-harness/FEATURE-011.md using the full replacement here, composed from approved CHANGE018/ddf6436f. Apply020 AFTER018 (and019's unrelated006/005 changes) to avoid overwriting approvedMCP coverage. Current specs remain until requiredtaskclosure/application. Preserve IDs and all unaffected requirements. Qualified matrix becomes Linux3.11/3.12/3.13 +MacARM3.12; packageclean-installs eachOS3.12, branchcoverage>=85% perretainedcell, lintonce andbothOSnative/allfiveMCP/cycle remain. No runtimeban or universal qualificationclaim for otherMacPython versions.

# Delivery boundaries
ProposedTASK086 (initial3points): minimal ci.ymlmatrix +exactREQUIRED_CI_JOBS/releasevalidation/owningchecks update. Manager migrates branchprotection to exactseven retained names only after coherent seven-jobqualification; preserve appidentity/enforcement andserverwarninghistory. Do not temporarily disable allchecks, pickoldergreen orcountskipped retained jobs aspasses. No Nativeprovisioner/oracle/watchdog/dependency/platform changes. Docs matrix wording stays in active083;081 depends086 andstillrequires finaldocs-inclusive sameSHA stability/build-only/review/privacydelta/tag.

Independent static verification and exact owner approval precede086implementation. Estimation prerequisite: one affectedbatch086+revised081; preserve initial/prior0815 andall closedestimates.083developer mustreachsafecheckpoint/agreeswitch before changingactiveassignment; preserveall docs edits. No newPR/branch/duplicatedevidence or speculativeCIframework.

Mind(manager): reused currentworkflow/spec/source and officialPythonrelease/GitHubcapacity findings; this is an explicit owner-driven coverage decision, not inference that Pythonversions are identical. No new reusable finding beyond existing capacitynote.

# Review
PASS — reviewer/1 independent static review of the complete CHANGE020 packet at0324286c (CHANGE.md plus composed FEATURE011), against approved CHANGE018/ddf6436f and current d3b21cc7 workflow/release validator. No BLOCKER/DEBT. Owner intent is preserved: Linux3.11/3.12/3.13 +MacARM3.12 yields four portable cells and only two Mac allocations total; this is qualification policy, not a runtime-version refusal or proof that untested MacPython versions are equivalent.

The exact retained required-name set resolves unambiguously from the unchanged workflow name template: `Portable ubuntu-latest Python 3.11`, `Portable ubuntu-latest Python 3.12`, `Portable ubuntu-latest Python 3.13`, `Portable macos-15 Python 3.12`, `Workflow lint`, `Native Linux all five and one shared cycle`, `Native macOS all five and one shared cycle`. TASK086 must align workflow expansion, REQUIRED_CI_JOBS and manager-owned protection migration to these seven names/app identity; the proposal explicitly forbids missing/failed/cancelled/skipped retained gates, old-green fallback and temporary check disablement.

Compared full FEATURE011 with018: only R6/R8/R10 matrix/count wording changes. Each retained portable cell keeps the existing >=85% branch gate/Darwin tests; fresh offline wheel+sdist checks remain on each OS/Python3.12, lint/format/requirements/workflow checks once. Separate Linux/Mac native3.12 jobs retain allfive clients, actual MCP roundtrips/history cycle, latest acquisition, no-paid-inference isolation, existing watchdogs and cleanup; no dependency/provisioner/oracle/platform/retry framework added. Final docs-inclusive exact-main three complete seven-job greens, latest exact-SHA CI validation, build-only Release, privacy delta, independent readiness, authorized tag/Trusted Publishing remain binding through unchanged clauses and affected081 plan. Current nine-job obligations are not retroactively waived while020 is draft;081's old counts remain historical/current until approved policy is implemented, as its explicit disposition states.

Application after018 coordinates the sole overlapping FEATURE011 path;019 affects other features. Proposed086+affected081 estimate batch and083 safe checkpoint are bounded delivery prerequisites, not component re-review or a new product gate. No unresolved material design choice, extra model, questionnaire or fresh Native proof is needed for static approval. This verdict does not approve implementation/protection edits or claim successful qualification: exact owner approval and the stated estimate/activation prerequisites remain with manager/owner.

Mind: recalled NORM001, spec REQUIREMENTS/LIFECYCLE and QUALITY plus established CI availability/retention scope. Existing originalCI evidence is sufficient context; no new reusable lesson or proof artifact to capture. No implementation, Native execution or external settings mutation performed.


# Owner authorization and verified policy
Owner explicitly directed "consolidate jobs and test only Python 3.12 on macOS while retaining all three on Linux" on2026-12-23, selecting the exact coverage reduction proposed immediately before it. Record that direction as approval of this matrix/count delta, independently PASSed by reviewer/1 at0324286c (fullFEATURE011 bytes unchanged). No new behavior beyond that instruction is added: seven retained checks, four portable combinations and twoMac allocations; no native/coverage/package/safeguard waiver on retained jobs. No additional generic confirmation is needed for the already directed policy. Implementation still awaits agreed086/081estimates and canonical activation; current physicalworkflow/protection transition remains explicit.

# Application outcome
Manager applied exact owner-approved replacement artifacts after all related successful task closures, integrated same-source qualification and independent081 publication-readiness ACCEPT. Recorded approved revision: 0324286c. Applied coordinated order018 then019 then020; current011 ends at approvedseven-job matrix, current006 retains both018automation and019ignore contract. Baselines/new-file absence/conflicting overlaps verified before writes; no unaffected current contracts/norms changed. Exact tested public release sourcea5e3190d and artifacts remain unchanged; this local governance application does not claim publication. Approval/task/evidence history preserved under same stable changeID.
