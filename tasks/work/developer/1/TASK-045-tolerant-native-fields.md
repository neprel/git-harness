---
id: TASK-045
title: Tolerate evolving native fields and report operation-scoped errors
priority: 1
points: 13
worker: developer/1
reviewer: reviewer/1
change: CHANGE-012
specs: ["git-harness/FEATURE-003#R6", "git-harness/FEATURE-011#R7"]
depends_on: ["TASK-044"]
---

# Objective

Keep useful Git Harness operations working when the five native harnesses add
fields or omit nonessential fields. Make format drift visible through warnings;
missing indispensable data fails only the requested command clearly.

## Scope

Existing Codex, Claude, OpenCode, Pi and Antigravity native ingestion paths,
applicable hooks/extensions, existing command diagnostics and concise current
docs. Approved amendment revision200f9b8b, owner confirmation2026-12-09; unchanged
requirements use original CHANGE-0126180aaa7 and current unaffected contracts.
Build on accepted product70b6c1df/source63f000c1 and closed TASK-044 evidence.

No broad exact-key search-and-replace, generic compatibility registry/parser,
logging service, dependency, configuration option, public protocol/transport,
history migration or release/bootstrap action. Keep adapter-specific decisions
inside their adapters; reuse existing warning/error plumbing.

## Acceptance criteria

- [ ] For each of the five adapters, inspect actual native input consumers and
  implement applicable additional-field/missing-nonessential-field tolerance.
  Unknown unused fields do not veto otherwise useful operations. Use existing
  suitable defaults/verified equivalent sources where available, or omit an
  optional observation without inventing data. Do not require whole-schema
  equality or treat every formerly listed field as indispensable.
- [ ] Emit a visible existing console/log warning identifying harness, operation
  and affected field without dumping values, conversation content or credentials.
  Keep JSON/protocol stdout usable. Missing indispensable data with no verified
  supported source produces a clear existing command error, never fabricated
  success or a warning-only skip. Native sessions and unrelated workers remain.
- [ ] Preserve actual recipient/owner/peer/process/profile identity, original
  callback authority, admission uncertainty/no-retry, required conversation/tool
  content and sealed prefix/cursor/no-op integrity. Git Harness-owned internal
  receipts/indexes/protocols retain their existing validation. Unknown event data
  that prevents required history interpretation is not permission to drop it.
- [ ] Verify meaningful optional/additional-field positives and indispensable-data
  command-error negatives at affected native boundaries for all five adapters;
  verify warning visibility and preserved guards with existing adapter/CLI tests.
  Record exact source, coverage/limits and concise user docs. Run final portable
  checks once for the final change and reuse existing CI selections on the exact
  reviewed revision; no extra native pair matrix or local owner-client runs.

## Execution

Manager assigns developer/1 after verified TASK-044 closure. Evidence belongs in
probes/TASK-045-tolerant-native-fields/ when substantial. Existing read-only scope:
[prior touchpoints](../../../../probes/TASK-044-contract-docs-integration/final-regression/PENDING-FIELD-SCOPE.md).
This is guidance, not an exhaustive schema or extra requirement. Report actual
interface changes or scope conflicts before expanding the approved work.

Use isolated tests/local mocks, uv from works/, no paid inference or owner-native
clients/configuration. Native latest checks remain Linux Docker/hosted macOS.
Manager coordinates hosted push/dispatch after independent exact-source review;
no worker publication, version selection, session replacement or trigger action.
Coordinate the shared Git index before commits; preserve owner overlays/LICENSE.

## Review request

Reviewer/1 independently checks final exact source against approved200f9b8b,
field essentialness per operation, warning/error behavior and retained identity/
conversation/prefix guards. No preference-based schema strictness or extra scope.
Submit to global review inbox; manager routes final review. No self-review.

## Review

## Decisions

Initial estimate13: five existing native boundaries and warning propagation are
the uncertainty. Prefer the smallest adapter-local changes; report material scope
or effort deviation. Owner approval is recorded in CHANGE-012; do not ask again
for the same approved warning/command-error behavior.


Developer/1 implementation checkpoint2026-12-09: actual launch/thread unchanged.
Adapter-local native field warnings use existing stderr console, no new schema
registry/framework/deps/options. Five history boundaries preserve required data,
allow added unused fields and omit absent optional timestamps/displaymetadata.
Codex RPC accepts verified duplicate-ID omission, optional path/release; OpenCode
accepts additive envelope metadata/optional receipt time, retaining exact admission
identity and uncertainty/no-retry. Antigravity reads known SQLite columns byname,
accepts extra metadata columns/tables or absent optional metadata, retains exact
known-row sealedprefix; absent requiredtable/contentcolumns commanderror. Claude
lifecycle and Agy status metadata add visible warnings; Pi absent package release
is observational. Internal receipts/protocols/callback/owner formats unchanged.
Added real-decoder positive/negative/prefix/noop tests all5 +actual syncCLI errors
with unchangedregistration/nativefiles/no workerstop. Affected1186P/14.42s before
final receipt-diagnostic adjustment; original oldschema rejection test corrected,
one newtest used nonexistent NativeSession.client_version and was fixed without
product workaround. RuffP. Source/patch frozen under probes/TASK-045-tolerant-native-fields;
starting ONE final portable/current regression, no native/ownerclient/paidtests,
index/push/dispatch/publish. Review and nativeCI remain manager-coordinated.

Pre-nested exactsourceeb4de447 portable5240P/18native deselected/69warnings/123.31s/90.97% total. Concrete finalboundary finding:5 ordinarycases of nested structural fields accepted without field-specific warning (Codexpayload/Claudeblock/Pientry/OCbundle/Agywirefield255),5F before/5P after adapter-local diagnostics correction. No toolarguments/userdata traversal. Prior fullresults/source preserved with pre-nested prefix; final corrected source/patch refreshed. ONE final regression for newbytes now required; no native/client runs.

Corrected nested source0629df28 portable5240P/18deselected/71warnings/124.22s/90.98%. Final concrete missing-required-data diagnostic control showed1F: OpenCode APIError fielddata detail was hidden by existing queue uncertainty mapping. Added adapter-local fixed stderr error line naming data before existing exception; no admission/status/retry behavior changed;1P after. Preserved prior snapshot as pre-required-diagnostic; final current regression now for final22pathbytes. No further source expansion/native runs planned.


Final local implementation checkpoint source9982b29fa2f0837e2d12226ad43f934506e2c375745ca2c36c069963a6a18189,
patch6fd06ffd3281a4e01cb0db14691f1bfd3d00ab3fc88191069cfc55db94f9b7ba,
22changedpaths/436producthashes unchanged after finalchecks. Final portable5240P,
18native deselected/71warnings/125.54s,totalcoverage90.98%,CI-summary0F/E/skip/
branch85.79003181336161%/exit0. Ruffcheck/format342/reqmap/nativecollect18P,
whitespaceP/indexempty/LICENSEpreserved. Required nested/receipt diagnostic gaps
and prior exact snapshots retained, no unqualified result substitution. Evidence:
[RESULTS](../../../../probes/TASK-045-tolerant-native-fields/RESULTS.md),
[SCOPE](../../../../probes/TASK-045-tolerant-native-fields/SCOPE.md),
[exact review request](../../../../probes/TASK-045-tolerant-native-fields/REVIEW.md).
Request exact22path shared-index window via source-freeze-paths.json
a02ca07da90a9ebcfd90fccb7eccaf2b8b56cc4c747fac1b08a58390553035fe before sourcecommit.
No staging/native/paid/ownerclient/push/hosted/publication. Taskwork pending
independent source review and manager-coordinated exact-revision latest CI;
TASK044 native outcomes are not claimed for TASK045 changed bytes.

Sourceonlyfreeze commit781d736336ad60bb11bde7aa4489960c2afd32b1, exact22approvedinventorya02ca07d verified beforestage/result. All436 committed+diskproductbytes match testedsource9982b29f; rootLICENSEpreserved/indexempty/windowreleased. Fullpathreceipt probes/TASK-045-tolerant-native-fields/source-commit.json. Task stayswork for independent in-work review→freshCI; formalglobalreview after hostedcriteria. Holdsource/tests/native, metadata separately, no push/dispatch/publish.

Manager/1 in-work source review assignment: exact source781d736336ad60bb11bde7aa4489960c2afd32b1 / tested436-file9982b29f, approved amendment200f9b8b. Inspect TASK045 RESULTS/SCOPE/REVIEW/checks/raw final5240JUnit/coverage/source-commit and original task criteria. Verify all-five native-boundary tolerance, visible named-field warnings with usable JSON/protocol stdout, command-only essential-data failures and retained required conversation/identity/prefix/admission/internal format guards. Distinguish native optional structure from owned receipts; no schema-strictness preference or extra framework. Independently run only meaningful focused controls needed for confidence, no paid/native-owner clients or broad repeat absent concern. Task remains work until fresh hosted verification, so this is not final lifecycle acceptance. Record exact findings or readiness for manager CI coordination, no source/index/push/dispatch changes.

## Independent in-work review R1 — reviewer/1

ExactSOURCE781d736336ad60bb11bde7aa4489960c2afd32b1/tested9982b29f verified436
Git+disk hashes; rawXML5240P/coverage90.9794/branch85.7900 checked. NOT READY for
freshCI: P2 approvedwarning requirement incomplete at actual consumed structural
boundaries. Five ordinary controls retain successful content/admission but fail
to see affected-field warnings: Codex queue receipt extra, Codex/Pi/OpenCode text
block extras, Antigravity nested step payload field255. Two controls preserve
uncertain/no-retry and sealedprefix refusal. No fullschema refusal requested;
reuse adapterlocal warnings without user/toolargument traversal/newframework.
[Exact finding/repros/evidence](../../../../probes/TASK-045-tolerant-native-fields/reviewer-current/ASSESSMENT.md).
Task stays work/no transition;0reviewer source/index/native/dispatch actions.

Manager/1 in-work R1 disposition: reviewer-current/ASSESSMENT.md concrete five missing warnings are within approved200f visibility requirement, not schema refusal or damaged content/admission. Resume minimal adapter-local diagnostic completion for Codex queuedSubmission and text blocks, Pi/OpenCode text blocks, Agy known typed nested step payload. Preserve successful useful behavior and original receipt/prefix/uncertainty guards; no recursive user/tool-argument traversal or compatibility framework. Use unchanged independent five failing controls plus guard controls and focused existing tests; then verify final changed source. Task stays work, no new owner approval or native replay needed for diagnostic finding; CI remains held until exact revised review.


Developer R1 correction: reviewed ASSESSMENT and unchanged test_warning_boundaries.py.
Completed existing adapter-local warnings for exact CodexqueuedSubmission/textblocks,
Pi/OpenCodetextblocks and Agyknownuserpayload19/field255. Added15productlines across5
existingfiles, no parser/admission/content changes or toolargument traversal.
Unchanged reviewer7controls GREEN (prior exact781d red5F/2P retained by reviewer),
includinguncertain/no-retry/sealedprefix; affectedexisting399P/1.36s. Existingtests
strengthened with exactnested/receipt cases, Codexbothsupportedmessageplanes, no new
framework. Corrected10pathsource/patch frozen in correction-r1; fullfinalregression
now authorized by concreteR1. Taskwork/0Native/indexempty; no push/CI before revisedreview.


R1 final local correction ready: source2e00a0a0e1bd47fcea6df7d763c2c59ed8038f13965ef6965aaff00da3ec738f,
patch9260ede8/10paths,15product diagnosticlines only. Unchanged independent7P,
affected399P; final5243P/18native deselected/72warnings/119.09s,total90.98%,
branch85.7747970349453%/CI-summary0F/E/skip/exit0. Ruff/format342/reqmap/nativecollectP,
436sourcehashes/whitespace verified, indexempty/0Native/LICENSEintact.
[Corrected RESULTS](../../../../probes/TASK-045-tolerant-native-fields/correction-r1/RESULTS.md)
and [revised review request](../../../../probes/TASK-045-tolerant-native-fields/correction-r1/REVIEW.md)
retain exact scope/unchanged reprohash/limits, prior source781d rejection intact.
Request exact10path sourceindexwindow inventory4608a904473b8a9f54856d24390878f1ba62d53b4563efa5f59b120d23c45fcd
before correctedcommit. Taskwork pendingrevisedreview/freshCI, no globalmove/native/push/dispatch.

R1 sourceonlyfreeze commitfe5bf49f81f176404a0885df748ebbdfe34d64a9, exact10approvedinventory4608a904 staged/result/hashes verified; all436 committed+diskproductbytes match tested2e00a0a0. RootLICENSEpreserved/indexempty/windowreleased. Pathreceipt correction-r1/source-commit.json. Holdsource/tests/native for revisedindependentreview→managerfreshCI; metadatainventory separately after reviewerappend. No globalmove/push/dispatch/publication.

Manager/1 revised in-work review assignment: exact corrected sourcefe5bf49f81f176404a0885df748ebbdfe34d64a9 / final436-map2e00a0a0, correction-r1/RESULTS.md/REVIEW.md/source-commit/checks/rawfinal5243XML/coverage. Recheck R1 using unchanged seven independent controls and retained initial-source review for unaffected paths. Verify warnings now name all five demonstrated structural additions while useful data/admission, uncertain no-retry and sealed prefixes remain unchanged. Record exact verdict/remaining concrete finding; no full/native rerun absent concern, no source/index/push/dispatch. Task remains work for fresh CI after readiness, not final task acceptance.

## Independent revised review — reviewer/1

SOURCEfe5bf49f/tested2e00a0a0 all436Git+disk hashes verified; raw5243P/coverage
recomputed. R1 CLOSED: unchanged7independentcontrols pass0.08s with content/
admission/warnings/privacy/uncertain-noretry/sealedprefix intact. New concrete
R2 P2: Antigravity warning guard covers usertype14 only; existing assistanttype15/
payload20 with additional255 preserves fullcontent/noop but gives NO255warning.
One ordinarycontrol1F0.08s after successful functionality/privacy assertions.
Same approved affected-field visibility requirement, no newtype/framework/
userargument traversal/schema veto. NOT READY for freshCI pending narrow local
warning completion; taskwork/no transition. [Focused verdict and reproducible
evidence](../../../../probes/TASK-045-tolerant-native-fields/reviewer-r1-recheck/ASSESSMENT.md).
0reviewer source/index/native/dispatch; prior R1 evidence preserved.

Manager/1 revised review disposition: R1 independently closed (unchanged7 controls pass); R2 concrete assistant-step15/payload20 additional255 warning is within the same approved requirement. Complete existing Agy assistant structural diagnostics without changing useful content/codec/admission behavior. Inspect adjacent already supported structural branches for the same asymmetric omission so completion is systematic within current consumers, not an ever-growing new-type/parser matrix. Use existing known field sets/helpers, do not traverse tool arguments or introduce schema refusal/framework. Preserve R1/R2 raw findings and run unchanged control plus affected preservation tests; source/CI remain held until revised exact review. No owner approval or native replay needed for this diagnostic completion.

R2 assistant warning added via existinghelper/known1,7,20 set; unchanged R1+R2 independentcontrols8P. Per manager once-only adjacent-existing structuralinspection, actualfixture controls expose13 additional same-pattern missingwarning failures in supportedcompaction/externalinput/toolresult/call/media branches; each first proves unchanged usefuldata/noop/privacy then missing255diagnostic. Existing Native shapes/counters unchanged; no newtype/argument traversal/framework. Fixing localwarnings at already-parsed structuralfieldsets only, before finalaffected/regression freeze. Redraw correction-r2-adjacent-before.log retained; no Native/index/externalaction.


R2 and manager-requested once-only adjacent-known-structure check corrected.
Existing helper now names unused fields in assistantpayload20, supportedcompaction/
externalagent/toolcall+result/media structures already parsed by codec. No newtype,
parser, schema veto, registry, argument traversal, content/loss/admission changes.
Known outermetadata5 is now recognized; parsedtool metadata fields reused instead
of parsing twice, identity comparisons unchanged. Actual adjacent13F→13P, unchanged
R1+R2independent8P, fullaffectedAgy+reviewers556P/15.62s. Added source/column metadata
privacy+samecontent/noop/sealedprefix controls. Oneproductfile+4existingtestfiles,
source/patch/freeze under correction-r2. Starting ONE final changed-source
regression due concrete R2/adjacent findings;0Native/indexempty,no push/CI.


R2 final local source94ab39ff00dd857a22c394d6c2908dab5e94b477d3a21a62e184d54a0c4de2a5,
patch82d53a78436fd1d7f8946ee5d62d1f3477b476cbd76bbc8592ab656a2d7c017e;
all436 diskhashes matched after final5254P/18native deselected/77warnings/118.86s,
total90.99%, branch85.77981651376147%, CI-summary0F/E/skip/exit0. Ruff/format342/
requirements/nativecollect18/whitespaceP; indexempty/LICENSEpreserved. Unchanged
reviewerR1/R2 controls8P; adjacent13F→13P; affected556P/15.62s. Evidence and exact
review request: probes/TASK-045-tolerant-native-fields/correction-r2/RESULTS.md,
REVIEW.md/checks.json. Request exact5path indexwindow with inventorye5031775bc0b039494bf5cb650508e6d2f9fa43104568dc1ab4407b46e1521fb before staging.
Task stayswork pending independent revised review→managerfreshCI; no Native,
ownerclient/paidinference/push/dispatch/publication. Prior raw evidence retained.


R2 source-only freeze ec58394233ba370a2b9cd6bae8bc89636c533f3f, parentfe5bf49f, exact5 manager-authorized paths/inventorye5031775 verified before staging and after commit. All436 Git+disk hashes match tested94ab39ff; rootLICENSEpreserved/indexempty/windowreleased. Receipt probes/TASK-045-tolerant-native-fields/correction-r2/source-commit.json; FREEZE.md clarifies chronology. Holdsource/tests/native/push/CI pending revised independent review. Taskwork, metadata refresh after verdict.

Manager/1 R2 exact-source in-work review assignment: ec58394233ba370a2b9cd6bae8bc89636c533f3f / tested436-map94ab39ff, correction-r2 RESULTS/REVIEW/FREEZE/source-commit/checks/rawfinal5254XML/coverage. Verify R2 assistant warning and once-only adjacent already supported structural helper diagnostics, using unchanged R1/R2 independent controls and useful-content/privacy/no-op/prefix preservation; retain earlier closed findings as scoped evidence. No new format/schema refusal/framework or user argument traversal permitted. Reuse prior reviews for unaffected paths; focused controls only absent concrete concern. Record readiness for manager fresh CI or precise remaining blocker. Task remains work until hosted checks, no source/index/push/dispatch/native-client action.

## Independent final local R2 re-review — reviewer/1

ExactSOURCEec58394233ba370a2b9cd6bae8bc89636c533f3f/tested94ab39ff all436Git+disk
hashes and20evidencehashes verified. R2 CLOSED; R1 remains CLOSED: unchanged
8independentcontrolsP0.11s, adjacent17focusedP/97deselected0.20s. Useful content/
admission/noop/privacy, uncertainnoretry/sealedprefix preserved; diagnostics only
at already-supported structures, no toolargstraversal/newtype/schema-veto/framework.
Rawfinal5254P/0F/E/skip; coverage90.9869/branch85.7798 recomputed. Reuse initial
review on unaffectedpaths. NO BLOCKING LOCAL FINDING: READY for manager exact
revision FRESH CI COORDINATION, not finalacceptance/closure. Taskwork; freshhosted
LinuxARM64/macOSIntel allfive+onecycle each pending.0reviewer source/index/native/
push/dispatch. [Verdict and exact evidence](../../../../probes/TASK-045-tolerant-native-fields/reviewer-r2-recheck/ASSESSMENT.md).

Manager/1 hosted coordination: independent exact-source local review closed R1/R2 and found no blocker at ec583942/tested94ab39ff. Exact113-path metadata c67dd008 preserves all436 product bytes; previous remote maine97752b2 is ancestor. Authorize one normal fast-forward push of this reviewed candidate and this decision to main existing CI trigger, no duplicate dispatch. Existing workflow resolves latest clients afresh and runs required Linux/macOS portable/adapter/cycle gates with unchanged isolation/mocks/audit. Reviewer/1 sole standard watcher after exact run assignment; developer holds source. No tag/release/publication/install/fleet action. Task stays work pending hosted evidence and final formal review.
