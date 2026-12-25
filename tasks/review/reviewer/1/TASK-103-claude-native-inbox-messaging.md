---
id: TASK-103
title: Replace Claude Channels with a small native Inbox sender
priority: 1
points: 5
estimate_status: agreed
worker: developer/1
reviewer: reviewer/1
change: CHANGE-023
specs: ["git-harness", "git-harness/FEATURE-001", "git-harness/FEATURE-003", "git-harness/FEATURE-006", "git-harness/FEATURE-008", "git-harness/FEATURE-013"]
depends_on: ["TASK-102"]
---
# Objective
Replace Claude Channels with a small native Inbox sender.

## Scope
Implement the approved direct native Inbox Socket messaging path and selective owned Channels migration. Use Python stdlib and existing adapter/config/discovery interfaces; no broker, receipt listener, borrowed recipient token, forged permission class, terminal input or dependency. Preserve general MCP tools, literal message/from routing, custom/default profiles/nested targets and native policy. Completed supported submission returns accepted0 without an extra ack; partial/failed unknown sends remain5/no retry. Integrate actual Native peer message history with existing owning codec/prefix rules; no arbitrary tail promotion or context stripping.

Approved full023 artifact revision e3c70b8e/PASSfc566720; owner approval b000de1e. Use proposed change contracts during execution, recordedbase for unaffected clauses; current specs apply only after readinessclosure. Preserve logical identity, existinghistory/userconfig/index and acceptedhistoricalevidence. No productwork until managerverifies ONE scopedimplementationestimatebatch and activateseligibleassignment.

## Acceptance criteria
- [x] Current selected native Inbox discovery and one bounded framed send replace owned development Channels launch/server/bridge delivery; no replacement transport service or terminal fallback.
- [x] Exactly recognized old owned Channels resources are removed idempotently; general MCP/user hooks/config/trust and unknown customized entries are preserved.
- [x] Completed submission versus known refusal/unavailable/partial unknown outcomes follow approved003; no fake model/receipt guarantee or automatic retry.
- [ ] Owning protocol/history/config/discovery and negative controls preserve exact text/from/currentSID, branch/provenance/losses, ordinary direct/managed fresh/resume/clear and installation resource behavior.
- [ ] Component source/docs/requirements/parity and appropriate focused checks are ready for independent review; actual final bothOS Native receiving/reply/persistence qualifications remain108 without invented credit.

## Progress
Affected correction submitted at **1bfd93d2c50371fecf7dd90754dfb79c5c21c1fd** on initial componenta04fadca. Exactly three paths: Inbox same-child publication, its causal owning control and two requirement-map rows. TASK104 remains a read-only mapping checkpoint and adds no product changes to this source.

B1: preserve the complete validated current opaque history_context as well as any socket for the same actual process/runtime/SID/cwd/profile. The pending supervisor's version-enriched encoding does not replace a hook context already used by a valid checkpoint. Socket absence does not disable this preservation. The helper retains the caller's captured owner; no codec/context-equality/foreign-profile guard is relaxed. Actual Core registration followed by history._Synchronization.native with an existing checkpoint reproduced the exact context conflict on a04 in BOTH socket-present/absent variants (**2 RED**). After correction the affected Inbox/binding/read-context/start/supervisor group is **93 PASS**, Ruff PASS. Existing wrong-source/profile and old-sender negatives remain.

B2: docs/testing.md changes ONLY the two affected003/008 proof-map rows to existing Inbox/binding/configuration tests and completed-submission semantics. Deleted test references/operational Channels expectations are gone there; actual Native receiving/reply/persistence and bothOS remain explicitly TASK108-held. Two-row comparison/path existence/diffcheck PASS.

Initiala04 proof is reused within its unchanged scope:1887 Claude units,171 affected shared checks, edited-doc links, candidate-wheel source/resource parity and fresh offline locked installed-wheel configuration/cleanup/user-preservation/idempotence. No claim that the old wheel is byte-identical to this changed source; configuration/resources/packaging are unchanged and final fresh distributions remain108. No extra Native/model/test freshness replay, dependency/version/workflow/current-spec change, owner profile action or new receipt mechanism. Native basic-consumption research retains its original limits; no persisted Inbox format or policy outcome is inferred from provider text. Existing Core ledger removal/shared detach/periodic history remain104–106. Mind: applied the existing native-binding-retention lesson to full same-source opaque context, not socket alone; the regression adds implementation proof, not a new Native fact or duplicate note.

## Estimation
Initial manager proposal **5 points** is preserved. Developer/1 proposes **5 points**. The native Inbox discovery/frame and selective owned Channels removal are bounded adapter/config changes, with exact text/from routing, current-session checks and Native peer-history handling. TASK-097 (5) coupled managed Claude delivery with native-only routing; TASK-092 (5) covered finite launcher/record compatibility. Reuse those mechanisms and existing configuration/history controls. Wire receiving/persistence behavior still needs the owning implementation checks and final TASK-108 Native qualification; this is not an estimate for further protocol research or a receipt service.

This is the single approved CHANGE-023 batch proposal. It adds no scope and grants no implementation or Native authority. Reviewer/1 has one agreement/counter response; manager verifies the settled full batch before activation. Mind: recalled TASK-102 source/mode limits, NORM-001 and the completed comparables; no new knowledge capture is needed for estimation.

Reviewer/1 agrees **5 points**, 2026-12-25, in the single six-task CHANGE-023 response. Agree5: finite Native Inbox/config/codec adaptation is comparable to097/092; actual receiving qualification is separated into108, with no receipt service or additional protocol research counted. Initial manager/developer proposal and scope history above remain. This settles estimation only; manager verifies the committed batch before activation, with no implementation, Native or product acceptance implied.

## Review request
Direct affected return to original reviewer/1 for B1/B2 at exactsource **1bfd93d2c50371fecf7dd90754dfb79c5c21c1fd**. Inspect the three-path correction, causal2RED→93P and unchanged foreign/context guards; reuse the rest of the initiala04 review/evidence at its disclosed scope. No Native, full-suite or package freshness replay requested. Component preparation is not self-acceptance; actual Native and final release qualification remain108. Original reviewer findings below are preserved for disposition.

## Review
### Initial component review — reviewer/1, 2026-12-25
**RETURN — B1/B2 below.** Exact sourcea04fadca402d3fbad2ec840c0c2c9818ff0094b1 versus qualified5d080849, approved023e3c70b8e. Reviewed authored39product paths and relevant preserved Core publication/history boundaries; reused submitted1887Claude/171shared/Ruff/fresh installed-wheel configuration evidence at its stated scope. TASK104 WIP/live-source changes are excluded. No Native/freshness replay, product edit, new gate or scope expansion.

**B1 — same-child endpoint merge changes a checkpointed native history context.** `channel_binding.starting()` creates its context with `read_context.encode(native, home)` (client_version=None); the real supervisor creates its candidate with observed.client_version. `inbox.preserve_endpoint()` verifies matching process/runtime/SID/cwd/home and copies the current socket, but leaves the candidate history_context instead of the already validated current context. A legal hook publication→ordinary sync/checkpoint→supervisor publication can therefore change the opaque context for the same source. `history._Synchronization.native.captured()` then raises `native proof and checkpoint contexts disagree`; this violates approved003R1 opaque-origin continuity and008R1/103AC4 history preservation. Existing new binding test constructs pending by replacing the registered object, so misses the supervisor's real context enrichment.

An in-memory source control executed the actual pinned encode, preserve_endpoint and captured-source guard functions with synthetic same-source/process/home/checkpoint objects: the socket was preserved, context changed None→2.1.358, and the exact conflict was raised. This is a deterministic boundary control, not a Native incident-cause or full Core integration claim. Minimum correction: preserve the complete already validated same-source current history_context along with the endpoint under the existing registration serialization, without borrowing a foreign source/profile or weakening equality/prefix guards. Add the realistic differing-version candidate/order negative to the existing owning fixture; preserve foreign process/SID/home refusal.

**B2 — affected requirement map still names deleted proof and superseded semantics.** `works/docs/testing.md:263–264` references deleted `unit/test_claude_channel.py`, labels the active interface Channels, and describes old UNCERTAIN5 behavior instead of the new Inbox completed-submission result. Approved011R1 requires the affected requirement-to-proof map and103AC5 includes requirements/docs. Minimum correction: update these affected mappings to the actual Inbox/binding/config controls and new submission meaning, keeping actual receiving/reply/persistence/bothOS qualification explicitly TASK108-held. No broad documentation rewrite or new execution is needed.

No additional blocker identified in this component inspection. One framed stdlib send, no application-ACK dependency, pre-write unavailable versus attempted-write uncertain5/no retry, native-only routing, selective exact-owned legacy cleanup/general-MCP preservation and removal of operational bridge assets are otherwise coherent at the submitted source/controls scope. Native envelope/history/policy/clear/resume/bothOS proof remains108; existing Core ledgers/shared detach/periodic sync belong104–106 and are not rejection grounds here. Return directly to original developer1; preserve104 WIP and use a correction pin scoped to103. Affected re-review should reuse adequate unchanged proof. Mind: applied the existing native-binding-retention complete-context lesson and NORM001; no new raw evidence/knowledge duplicate required.


## Decisions
Ownerapprovedexact023packet; task-estimate/activation remains separate. No duplicateproof/receipt/substituteframework or silentrequirement/gate waiver.

## Manager activation
Activated2026-12-25 after the release estimation prerequisite for ALL six implementation tasks, exact packet approval b000de1e and closed discovery102. Proceed with the smallest direct adapter implementation and selective configuration cleanup under approved008/003, reusing existing interfaces/resources. No new owner/receipt framework, sender spoofing/target-token borrowing, broad registry scan or terminal fallback. No owner clients/profiles, real credentials/paid inference, dependency/workflow/version/publication change. Full actual bothOS/finalgates remain108; run necessary affected owning checks, not unrelated freshness suites. Routine concrete correction/investigation needs no additional manager grant; escalate material scope/contract/effort/method changes or repeated-failure intervention per PLANNING. Submit the coherent component through normal reviewinbox, preserve sharedindex/owner files and commit task handoff before notifying.

### Manager baseline disposition
Read-only manager inspection at c26 and d7ccc1be found the reported docs/mcp.md, commands/mcp.py, mcp_server.py, mcp_configuration.py, opencode/exit.py and Claude continuation/import-preparation test paths present/equalHEAD, while developer reports them different/absent. Cause of the contradictory observations is UNKNOWN; neither owner attribution nor product failure is established. Do not restore, stage or overwrite unowned bytes or infer source coherence through the stale shared index.

Authorize routine workspace isolation: create ONE detached Git worktree outside the main repository at exact current committed privateHEAD, with no branch/PR/push or nested repository; apply ONLY independently attributable authored103 delta, including its deliberate deletions/newfiles. Compare using actual absolute filesystem bytes versus explicit Git blobs, not a one-tree diff contaminated by the stale main index. Preserve all mainworktree/owner bytes and its realindex; keep task administration in main. Use the approved uv project environment rooted in isolated works/ so tests import that source, not a borrowed editable environment. Commit coherent103source on the isolated baseline; manager integrates acceptedsource later without pulling foreign changes into it. No Native, newdependency/methodframework or fresh broadtest replay follows from this baseline correction. If authored delta is ambiguous preserve it and report the exact path rather than guessing. Routine necessary owning checks may resume in isolation; this is a workspace-safety disposition within103, not a new implementation approval hop.

### Baseline resolution
Developer confirmed through direct absolute filesystem-vsHEAD inspection that all31tracked product deltas and the three new files are authored103 changes. Reported unrelated files are present/equalHEAD; the prior interpretation used one-tree git diff against the intentionally stale realindex. No owner deletion, dynamic external change or unowned product delta is established. Earlier uncertainty/isolation disposition is superseded by this concrete attribution; do not create an unnecessary worktree. Continue in the current checkout using actualbytes/two-explicittrees/alternateHEADindex for parity/sourcecommits. No reset/restore/mainindex mutation occurred; prior mistaken checkpoint remains historical. Necessary owning tests/docs/sourcehandoff continue under the existing assignment without a new approval hop or Native/freshness replay.
