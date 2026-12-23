---
id: CHANGE-020
title: Reduce macOS Python matrix and required runner allocations
status: draft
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
Pending reviewer/1 static review; discoverychoice confirmed, implementation not started.
