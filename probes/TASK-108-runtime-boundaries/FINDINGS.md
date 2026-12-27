Current applicability: historical d8a9/source-case findings below. The operative implementation scope is the revised CHANGE-02384b08cdf/f06121ff; all earlier Native permissions and the rejected c38 plan are superseded. No Native handles remain active by known owned case facts.

# Fresh Codex API creation is not recorded-session resume

The existing isolated Codex owned node atc68a60c8 failed during bootstrap: Native0.180.0 returned -32600 to thread/resume because the selected zero-turn thread had no rollout. The normal four-hook review prompt appeared, then the hooks-browser wait observed Core exit. Empty hook-command output is not proof of a hook parsing or trust failure. The cleanup final-sync warning is separately unattributed.

The selected terminal, controller state, generated configuration and diagnostics are retained privately behind `/tmp/task108-prepared`, under `reports/codex-owned-c68a60c8.private`. No raw profile, terminal or Native response belongs in Git. The current implementation calls thread/start with the receiving cwd, retains the returned real SID, then launches remote TUI resume for that SID. Its checks for non-ephemeral/idle/empty state and loaded-root membership do not establish recorded-session durability.

## Pinned source boundary

Sources are commit `cc8ab2ea5654c15673ca3095fee461c88429a0c3` for the qualified0.180.0, not current main:

- [Thread processor](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/app-server/src/request_processors/thread_processor.rs): fresh threads have no rollout until their first turn. The loaded-thread resume path reads the stored thread before reuse. Legacy full-history reads do not provide the paginated persistence operation.
- [Local live writer](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/thread-store/src/local/live_writer.rs): creation and explicit persistence are separate operations; persistence can materialize initial metadata without model events.
- [TUI CLI](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/tui/src/cli.rs): the known resume-session input represents a recorded session. No supported hot-attach correction was established from the inspected qualified surface.
- [Stable ThreadStartParams schema](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/app-server-protocol/schema/json/v2/ThreadStartParams.json): this is not a complete inventory of experimental receiver fields. Absence here alone is not a universal unsupported-option claim.

Thus the current start→remote-resume combination is not qualified for a fresh zero-turn legacy conversation. The inspected route has no established smallest transparent correction. Plain remote fresh TUI is only a candidate if a supported actual frontend→returnedSID association exists; loaded-root counts, list differences and first shared callback cannot supply that association. Do not infer a new supported flag or API.

No dummy turn, fabricated rollout, changed SID, archival workaround, paginated-mode substitution, caller permission/model/profile override, shared-daemon stop or endpoint census is selected. Existing requested/saved/imported conversation paths must never create a replacement as a workaround.

A future bounded proposal must show a supported Native zero-turn creation/attach path with the same receiving cwd/HOME/config/model/gateway/policy and real SID, then own a causal independent-attach-before-inference control. It must preserve saved-SID resume, unknown-creation no-retry, exact parent/frontend association and shared backend survival. Actual changed Native verification follows manager disposition; there is no product edit or retry grant from this finding. Manager may split a material bootstrap algorithm correction rather than hide it in integration.

## Other independent current limits

Pi1.12 initial idle observation atc68 also failed with generic current-session unavailability after only trust, provider0. The archive retains one selected SID/socket/origin but no exact current SDK reply or pre-catch discover exception. No version or SDK validity cause is established. The committed81ae5944 manager disposition permits only existing TEST/private capture of already-computed selected probe data and closed pre-catch exception facts, with no extra query/input, before a separately bounded changed-fixture diagnostic.

OpenCode2.6.7 c68 reached the existing900 watchdog. Its corrected private retention survived: the last actual check was5/UNKNOWN with a generic root-or-backend reason and empty stderr. The interrupted pytest failure count is not a completed functional gate. Inner probe/HTTP subcause remains unretained; no third execution or product correction is selected. The original43 timeout remains unknown at its narrower evidence scope.


## Actual-mode persistence refinement

The failed case retained SID/cwd/target only; its actual returned history mode is unknown. The pinned thread_start default selects Paginated only when the receiving Native store supports it. In load_live_thread_view, an actual Paginated includeTurns read calls Native persist_thread before paginated_thread_full_turns. That helper exhausts ASC/FULL pages until no next cursor and rejects repeated cursors. live_writer explicitly defines Persist as writing initial SessionMeta before turns and treats JSONL as canonical. Existing Git Harness decoding already accepts paginated contiguous ordinals; no new format reader is proposed.

This supports assessing a fresh-only actual-mode route, distinct from forcing Paginated: retain the actual mode/root/config, request the supported complete read, then verify the actual same-SID persisted source through the existing index/rollout reader and codec before exact-SID remote resume. The returned path is constructed before persistence and may remain null, so it alone cannot prove durability. Actual Legacy still lacks this inspected persistence seam. No implementation or new Native observation follows from this refinement.

## Pi actual listener validator

The e693 diagnostic retained ProtocolError at protocol._exchange129: the response did not contain exactly one LF frame. The Node resource calls undefined same() in its request-key validator; no definition/import exists. A controlled actual listen extraction with real Python protocol.inspect reproduces the same EOF failure. The manager-authorized inline ordered-array comparison removes that undefined call without changing accepted keys/order/canonical JSON/version/operation. The controlled listener then accepts observation/bound probe/SEND and refuses malformed, missing, extra, reordered, duplicate, invalid UTF8 and multiple/oversize frames without reaching the callback. The SDK callback is synthetic; corrected Native receiving remains unverified until the one authorized case.


## Pi reload endpoint continuity boundary

The corrected 2e case passes the existing Native reload-completion wait, then fails current-session discovery. Its first retained exception is FileNotFoundError/errno2 in protocol._endpoint; Native reports publication failure. Two provider calls/replies and earlier explicit sync remain scoped positives; reload completion is not current SDK readiness.

The owning callback publishes with select=False. Core requires that callback action addresses match selected addresses, but reload creates a new private UDS after closing the old one. The callback therefore cannot refresh that selected endpoint. A parent-only descriptor refresh would additionally conflict with captured worker endpoint equality, so it is not a complete resource-preserving correction. No safe callback takeover, unavailable-owner inference or persistent proof scheme is selected. This supported boundary needs a bounded lifecycle/resource design disposition; no retry or product fix is inferred from it.


### Proposed ordinary resource address (read-only design)

The prepared Pi1.12.0 distribution supplies a concrete lifecycle ordering: core/agent-session.js3193–3228 awaits old session_shutdown(reason=reload), invalidates its runner, reloads resources, builds the new runtime and awaits new session_start. extensions/runner.js81–84 awaits handlers; extensions/loader.js524–528 disables module caching. An extension-global cache is therefore not an established handoff seam.

A smaller candidate is an ordinary stable resource locator derived by the existing prepare helper from its already validated actual Node UID/PID/birth. The same process gets the same private directory/socket across reload; another frontend or reused PID gets a different address. This name is never authority: the existing canonical directory/UID/mode, socket inode, kernel peer, SDK source/target and actual process checks remain mandatory. Prepare would precede listen; a new binding requires an absent socket and a validated private directory, never adoption/unlink of an unknown existing listener. Normal shutdown closes only the captured socket inode and removes only its empty directory. A delayed old close must refuse a replacement listener.

Awaited shutdown then fresh same-address binding could leave the descriptor and captured worker recipient unchanged, preserving all existing Core/worker guards. Required causal controls are actual Node close/rebind plus Python protocol/registration, wrong frontend/PID reuse, unsafe directory/active collision, fresh SDK binding, delayed cleanup, unknown/partial submission and normal exit. No global variable, owner file, token, registry, epoch or new activation protocol is proposed. This is a candidate for manager design disposition, not implemented support or Native qualification.


# Current scope supersession

The e173/c38bbec3 baseline-record restoration plan is superseded. Its exact proposal remains recoverable at c38bbec3:probes/TASK-108-runtime-boundaries/FINDINGS.md; no rollback was applied. Owner reaffirmed literal removal of both generated runtime families, then selected the full revised CHANGE-023 at84b08cdf/f06121ff. Current authority is that packet, TASK110 implementation and TASK108 integration, after packet review and the corrected estimate batch. The historical findings above are source/case-scoped observations, not permission to resume discarded daemon/thread/detach diagnostics or restore owner/checkpoint ledgers.

The operative storage outcome is record-identity union/time ordering, RAM-only source-change detection, no persistent checkpoints/progress or replacement runtime tree, adjacent atomic saving/rescanning and validated recovery of real old pending content before retirement. Native event content/IDs and actual recipient/resource safety remain. This probe does not choose another saving layout or weaken recovery guarantees; TASK110 owns the implementation under the reviewed packet.

## Current generated SQLite/WAL collection measurement

At product `2fc0d950` (common collector/AG reader unchanged from accepted `b54379de`), run from `works/`:

```sh
uv run --locked python ../probes/TASK-108-runtime-boundaries/sqlite-performance.py
```

The reproducer uses the existing owning serializer to generate isolated real SQLite databases, the actual Antigravity read-only backup/decoder and common collector with its parent-lifetime RAM cache. One ordinary generated writer remains open after its first table read. It appends only verified prefix-preserving rows through SQLite WAL, with automatic checkpointing disabled; both changes leave main-database mtime unchanged. There is no Native executable, SDK/model/provider, owner profile or new benchmark framework. Work is serial; no elapsed-time quota is asserted. Byte counts are serialized backup/common-file logical reads, not physical disk throughput.

| Initial events | Operation | Elapsed seconds | CPU seconds | Backup / common bytes read |
| --- | --- | ---: | ---: | ---: |
| 100 | Initial collection | 0.0204 | 0.0204 | 118,784 / 73,530 |
| 100 | Five unchanged opportunities | 0.0115 | 0.0115 | 0 / 0 |
| 100 | Two-event WAL append | 0.0187 | 0.0186 | 118,784 / 75,005 |
| 100 | 1,000-event WAL catch-up | 0.1951 | 0.1945 | 827,392 / 812,709 |
| 100 | Three unchanged afterward | 0.0087 | 0.0087 | 0 / 0 |
| 10,000 | Initial collection | 1.8219 | 1.8193 | 7,094,272 / 7,392,780 |
| 10,000 | Five unchanged opportunities | 0.0485 | 0.0485 | 0 / 0 |
| 10,000 | Two-event WAL append | 1.1796 | 1.1793 | 7,094,272 / 7,394,263 |
| 10,000 | 1,000-event WAL catch-up | 1.7244 | 1.4482 | 7,798,784 / 8,135,763 |
| 10,000 | Three unchanged afterward | 0.0307 | 0.0307 | 0 / 0 |

Final canonical counts are exactly1,102/11,002 with both runtime families absent. Each unchanged collection adds zero. Changed sources still require a full owning snapshot and event scan; this is not an incremental-progress protocol or proof that all changed reads are cheap. Actual Native terminal responsiveness remains unmeasured here and is still TASK108 qualification work.

The first probe enabled WAL without ever reading the generated writer's tables. Every subsequent reader changed SHM mtime/ctime and could not retain a source cache; five unchanged100-event opportunities serialized593,920 bytes. A normal first writer table read initializes its shared-index state, after which the existing product passes the measurements above. This is a cold/uninitialized-SHM setup sensitivity, not a demonstrated required live-Native workload defect. The preliminary SHM guard-change proposal was withdrawn; the conservative existing main/WAL/SHM stat checks remain unchanged. R1's conditional source-fit advice is not an optimization requirement or Native performance verdict.

## Current Claude clear-publication fixture data/action mismatch

The first current-source isolated Claude acceptance attempt at product2fc0d950/fixturee25a3959 failed its ordinary node (exit1); stop-first-failure prevented imported/direct nodes from executing. The latest prepared Claude2.1.358 version prerequisite passed separately. The actual owned-controller private report identifies AssertionError at `tests/native/claude/controller.py:1696`, the exact-key assertion in `await_clear_publication`. Do not confuse it with the separately retained preparation `controller.json`, or use older resume-history observations as the current failure site.

The assertion required selected keys to be exactly SID/socket. TASK110 legitimately preserves data-only history_cwd/context/path/sources/import identity in that record. A new real-descriptor control built with existing owning read-context, saved-location/import parsers and atomic publication reproduces that exact assertion. The minimum fixture change uses existing `action_endpoints` to compare the captured socket, excluding only declared history fields. Unknown action keys still refuse, including an undeclared history-looking name. Existing target/harness, actual same-child/profile/pane/IDLE, old/new SID and bounded read-only waiting checks remain, followed by actual current-session and captured-old-recipient refusal. No product or callback workaround, synthetic selection, input or retry is introduced.

Actual partial positives: the fresh strict original pair was saved (2events) and fresh Core exited0; both managed Inbox phases were observed and the strict provider accepted main plus resumed-main (2requests). Resumed final0/strict original final pair and actual new-SID descriptor publication were not proved. Failure cleanup was forced; timer cleanup facts are fixture observations, not parent-causation claims. The private archive and exact stopped owned containerbd4fe9425e7d retain the primary. Actual extra descriptor key names were not captured; their inferred type is not presented as a retained runtime fact.

The valid-metadata control failed at1696 before the correction; the unknown-action negative passed. After correction,308 owning fixture/context controls pass, retaining existing foreign socket/SID/process and budget negatives. This is TEST-source correction evidence, not a new Native pass. Product115 source/resource bytes remain2fc0d950; new fixture bytes require parity and changed-source verification before further qualification.

## Corrected clear fixture passes; imported selector rejects its recovered descriptor

At fixture66a03246/product2fc0d950, the same prepared artifact with frozen same-path read-only tests passed source115/test365/script7/installed115 parity and executed the corrected helper. Existing suite returned2PASS/1FAIL (19.64s): managed ordinary fresh/resume/clear and direct busy Inbox nodes passed their complete receiving/history/normal0/no-forced-cleanup oracles. The earlier firstF remains a failure, not retrospectively a pass. No need to repeat these unchanged nodes solely for freshness.

The remaining imported node failed with RuntimeError at import_controller.py99. It had already created one actual candidate, completed public readback/reuse and preserved its Native bytes; launch then captured the legitimate descriptor into previous. The fixture's unconditional previous-is-not-None veto is incompatible with that producer contract. This does not establish an imported Native receiving turn, normal0 or post-turn history suffix. The exact stopped owned container222ce014b24a and private archive preserve the primary.

The minimum selector correction accepts an existing Claude record only for the exact earlier verified candidate SID; missing candidate, foreign SID/harness or malformed section refuse. It neither adopts an owner from the record nor changes actual helper PID/birth/profile/cwd/target/SID proof. Existing actual Core candidate recovery and owned-Python helper positive controls were upgraded and produced2REDs before correction. After fixing the synthetic imported-base module binding in the latter control,160 focused checks and27 Python3.12 checks pass. No product, provider/turn quota, timeout, Native input or package bytes changed.

A bounded read-only search of the other active Native imported/clear producer-consumers found no additional same whole-section/preexisting-client veto. Exact wire key sets, copied-event identity completeness, tracked portable Git files and Native consent/config checks retain their distinct purposes. This source pass is not qualification of the other clients. Necessary changed-source Native verification must select only the imported node and preserve the two passing modes; a third new Claude failure requires manager disposition before further affected Native action.

## Current Codex primary report masked by cleanup

The first current existing Codex managed-composition node failed/stopped (1failure/exit1), preventing its ordinary and MCP nodes. Latest Codex0.180.0 version prerequisite passed separately. Product2fc0d950/current frozen fixture62e76389, source/install115/test365/script7 parity had passed in the prepared all-client image. Exact stopped owned container3109b84e31cd and its protected failure archive remain retained; no retry.

The capsule's assertion at545 is a wrapper, not the original cause. Retained owned-core.stderr has AssertionError at controller1698: a second process_alive check after pidfd_open. It establishes not-True, not whether the process ended or identity became unknown. The controller exception handler had saved its original error/trace only in RAM at1659. Before-cleanup checkpoint is Darwin-only, and the existing controller.json write at1720 was bypassed by that later cleanup assertion. No controller.json exists in the archive. Provider requests0/controller root invocation1 are scoped observations; Native view count/first failure/receiving remain unknown.

The existing before-cleanup export reports complete regular files. Closed exported target-A diagnostics are present without final-sync/owner-stop/shutdown uncertainty warnings; these do not identify the primary. No product, Node/version, profile, permission or backend-parentage diagnosis follows. Minimum proposed retention repair reuses the SAME existing report file/schema and atomic write before cleanup, with observer failure unable to replace the primary. Keep current PID/birth/pidfd refusal and deadlines; no guessed ended/UNKNOWN success, new census/logger/collector or lifecycle workaround. Causal actual-caller coverage and source assessment precede any changed-source diagnostic.

### Existing report published before cleanup

The minimum TEST-only retention correction atomically writes the same private controller.json at the beginning of finally, using its existing serialization/schema; final writing of actual cleanup facts remains. This precedes busy-provider release, export, terminal capture and resource cleanup. Publication is best-effort and never changes the stored primary on observer error. Strict identity/pidfd/signal behavior is unchanged; there is no death-versus-UNKNOWN inference or product fix.

Five actual controller-handler/finally/exit and capsule-guard controls fail before the change and pass afterward. Controlled identity outcomes cover ended and unknown cleanup; private files retain the primary, observer failure cannot replace it, and early result=passed cannot turn an actual nonzero cleanup exit into a passing capsule. Complete success still requires final cleanup facts. These execute actual source blocks with controlled resource boundaries and real atomic files/export; they do not claim a physical Linux pidfd/Native experiment. An initial temporary-directory name collision was TEST setup, corrected before the valid5RED.

Broader407 checks pass, including the existing owned-Python Darwin block/fail caller: Darwin's existing checkpoint can replace the same file with an incomplete closed prior projection, retaining original type/site without raw text. Its source-extraction fixture now supplies the actual new globals; no checkpoint/public-projection change. Python3.12 selected7 checks and Ruff pass. Original Native failure remains unclassified until an adequately retained changed-source diagnostic; no retry or receiving proof is supplied by this correction.

## Retained Codex primary: transient timer input versus saved-resource oracle

The one authorized changed510 diagnostic retained its actual primary in the existing private controller.json: KeyError definition at controller.timer_start728/main1473. Provider requests0/view1; no receiving/history/normal-exit qualification follows. Exact stopped890f51df and its protected archive remain. Original3109 primary remains unknown and is not retroactively assigned this cause.

The fixture's external1h background timer supplies --name but omitted --save, then requires runtime.definition and later actual parent restoration/newUUID. TimerCommand and CLI docs create a saved association only with --save; plain named execution is transient. The minimum correction adds that public boolean to the SAME initial call. It preserves real saved association, UUID/parent/exact-handle cleanup and all receiving/history/exit gates; no product, provider, prompt, turn quota or policy changes.

The existing four-world test now parses emitted arguments with the real CLI parser, deriving the saved-definition observation only from parsed.save instead of always manufacturing it. Existing external positive produces1RED before the flag; restored/foreign-parent/oldUUID controls remain. Afterward386 focused checks, four Python3.12 controls and Ruff/format pass. Manager2aad5503 permits one corrected same-node case only after affected review and source/install parity; a new failure/incomplete/missing primary stops the route. No such corrected Native result exists at this checkpoint.

## Prospective Codex locator and Pi parent capture

Corrected saved-timer b13's one authorized same-node Codex case failed later. First view Core0/receiving/private backend closure/exact external fixture cleanup passed; second zero-turn view returned Core5 versus required0, no forced cleanup/remaining Native. Retained closed diagnostic: HistoryConflict code6, history.collect2295. The supplied rollout path is prospective: no matching exported transcript or exact archived Native index row; canonical events/losses0 and no import. An immediately withdrawn early message inferred an index match before the actual query; there is no such match or mode/has_user_event observation.

The minimum owning absence predicate validates supplied HOME/namespace/exactSID path, requires FileNotFound and no Native index/legacy import/matching SID namespace. A path string alone no longer proves previous transcript content. Existing ended/empty canonical/loss/import and inactive-writer guards continue at callers, with the SAME predicate used for final collection and next empty continuation. Actual Core finalize→prepare reproduces collect2295 before the correction and succeeds afterward without erasing path/context or creating a rollout. Existing source/index/alias/error/active/unknown/content/import negatives remain; saved-loss is explicitly covered. No API-created thread, dummy turn, mode gate, new ledger or normal0 waiver. Manager bbf600ed/R1 fit requires coherent source/packages and affected review before one changed existing node.

Independent current Pi failed after actual successful SDK reload/worker-preservation checks: quit364/main731, Core1/no forced kill. Retained diagnostics matches the static parent warning at launch766, no confirmed launched selection; Native child's own exit and precise initial transient were not retained. A separate actual owned-Python/Core control reproduces premature capture=None when callback descriptor exists but SDK observations are temporarily unsupported/error. Parent now leaves these observations pending/read-only, retaining actual recipient/ancestry/CAS checks. The real interactive control reaches exact-recipient restore entry, actual managed file read/common union, child0/final collection and exact-created cleanup interface; original b13 function gives2RED. It does not claim real Native SDK or worker creation. Native fixture requires four existing common events/provenance BEFORE explicit sync, with an actual consumer refusal when publication is absent. No turn/quota/query-type/budget expansion.

Affected362 checks and Ruff/format pass. Test setup corrections are not causal product failures. New coherent coverage/portable/packages/actual Native evidence remains pending. Antigravity's three existing actual nodes passed separately/no private archive; no broad release/bothOS result follows.

## OpenCode external timer wait

Current a75 failed/incomplete at900s/outer124/inner1, with protected short workspace retained but no controller report. Retained routes reach unrelated; its actual view equals the hydrated root and the descriptor equals that root. Provider accepted2. Exact external timer PID record remains closed. Worker finally intentionally preserves this record for reaper or guarded stop, and read_workers includes it. The fixture waits for empty read_workers before checking original process death, so a valid closed record strands that wait. Prior process-death timing remains unknown. R1 source fit: first preserve captured/current facts, require original PID/birth positively ended, then exact original UUID/record/proof cleanup only; unknown/foreign/replaced/refused remains failure, no broad GC or parent-causation claim. Subsequent return route/receiving/normal0 remain required. No new OC attempt or completed correction at this checkpoint.

### Current corrected-source checks

At18a0f4a1, exact default cohort7717P/32Native-deselected/217.25s; actual branch5572/6550=85.06870229007633%, combined90.239%. Global Ruff/403format and Native requirement map pass. Fresh rebuilt1.0.10 wheel/sdist offline29 pass under3.13 and3.12, and both artifacts match all115 source/resource bytes. Python3.12 workflow cohort and existing Dockerfile selected-client image rebuild remain running at this checkpoint, no claimed outcome. R1 affected18a has no additional finding. These are controlled regression/package results, not corrected Native qualification or hosted/bothOS/final readiness.

### Exact external timer correction and portable result

OC TEST-only correction now retains the actual first WorkerRecord/proof. Its bounded last private report captures original/current rows/proof and original PID/birth liveness BEFORE assertions or cleanup. A positively ended original with an exact stale closed record may use only existing stop_captured_workers(original handle); exact absence needs no cleanup. Unknown, foreign, replacement, unclosed and refusal are failures. Descriptor/history pin is unchanged, and subsequent actual root-return/receiving/normal0 remain mandatory. This is explicit fixture cleanup, not a claim of a Core parent's automatic cleanup or a new product reaper.

The actual consumer uses a real published owned-Python closed worker, waits for its positive exit, removes only its exact record and preserves the live Native-owner process. Six distinct negative/observer cases preserve resources or primary errors; private0600 and closed public failure projection are checked.148 owning/readiness/resource checks, Python3.12seven checks and Ruff/format pass. Manager48860f17 permits one corrected same existing node only after affected review/parity; no new OC Native outcome yet.

Corrected18a's local macOSARM64 Python3.12 workflow cohort also passes7717/32Native-deselected/234.41s with actual branch5572/6550=85.06870229007633%. Existing Dockerfile selected-Codex build completed; network-none source115/test365/script7/installed115 parity passed with the current read-only fixture overlay. Selected-Pi image preparation remains running. No client ran during networked build, no corrected Native pass inferred. Fresh package evidence above remains unchanged in scope.

### Prospective-path cold consumer alignment

Before spending bbf600ed's next existing Codex case, bounded source inspection found a remaining deterministic consumer conflict: after qualified zero-turn absence, controller1574 still required cold history_path=None and accepted only a no-locator exception. Native can retain a prospective locator. The existing real Core finalize→prepare positive now also executes the actual Native cold block with the owning adapter and captured HOME; it fails1RED on1574 before correction.

The TEST correction preserves any supplied path (an unbound path may enrich), independently qualifies absence through the same strict owning helper, then accepts only exact MissingHistory/not_found with original SID/cwd/path/HOME. Without a locator, the existing precise no-path error remains required. Unsupported/foreign/malformed/read errors are not absence, and existing persisted-source branch stays strict.343 owning/gate checks and Ruff pass. Product18a/fresh package115 bytes unchanged; no new Native attempt, case, provider turn or allowance. Codex/Pi selected images now complete with115/365/7/installed115 network-none parity.

## Codex functional completion versus outer observation failure

At product18a/fixture39, retained8fcbc controller AND capsule result=passed; all five actual view exits are0/0/intentional5/0/0, forced cleanup0 and remaining Native0. The pytest node nevertheless fails at capsule554: KeyError new_owner. Actual producer has new_frontend after real distinct-TUI/stable-target/no-inference checks. The sole stale consumer key changes to new_frontend; no owner alias, ledger or lower oracle. Actual producer→capsule consumer reproduces the key error, then verifies exact six-boolean output and missing/new-field integer refusal;389 scoped checks pass. Original execution remainsF. No new Native attempt; manager dispositions whether read-only retained projection supplies adequate closed-stage evidence without replaying the passed controller.

## Pi concurrent common snapshot observation

Latest5a22 fails before explicit sync on HistoryConflict at _scan1474, exact static message history changed while reading saved events. Common publication occurred during the lock-free read. Cleanup Core0 and final saved4 exact known role/literal/source events are scoped durability facts; they do not prove the pre-exit four-event condition. No timer/reload or later B turn executed in this run.

Actual HistoryWriter/read interleavings reproduce both inner1474 and outer snapshot1511 (history changed during read-only inspection), then yield a stable4-event view. TEST poll recognizes ONLY these two exact HistoryConflict messages and returnsNone to existing pump/budget. Actual malformed JSON and conflicting event-ID controls still raise before explicit CLI sync; no transaction/tool/loss error bypass, new observer lock/write, Native query/input, turn or deadline. Two causal publication states fail before correction; combined Pi/Codex checks516P/Ruff/format afterward. Native inner1474 is observed, outer1511 is controlled evidence. New Native disposition remains required; no pass/retry inferred from the source correction.

### Authorized offline projection revalidation

Manager88c24264 permits actual pure projection/consumer execution against immutable retained passed controller/capsule, without replaying the Native client. That check passed for8fcbc: both retained results=passed/data agree, all5 expected exits0/0/5/0/0/resource closures, no forced/remaining Native and six exact boolean reopen facts. Current actual capsule projection wrote only into automatically removed scratch. Original controller/capsule/public execution bytes were compared afterward and remain unchanged; original pytest still1failure/exit1. Native queries0. The real producer/consumer control also preserves the supported existing-empty false facts, while missing/integer fields refuse (4P). This is post-processing revalidation plus scoped Native functional evidence, NOT a rewritten/unrun pytest or CI pass. Necessary unexecuted Codex modes may continue under88c; final CI still needs a real corrected node pass.

Manager88c also grants one corrected same Pi node after source/helper parity, with only the two causally demonstrated consistency guards treated as pending; no new result yet. Selected OC fresh image completed, all-client current-product preparation continues by existing recipe. No clients run during networked preparation.

### Performance method limit and preparation status

Manager/R1 select existing required Pi actual managed4 BEFORE explicit sync/currentSID/receiving/reload/quit/no-forced progress under the operating5s parent, composed with generated10k Native-file/SQLite/Core CPU/I/O and Python-echo/serial/no-hook/TTY-isolation evidence. A proposed side-store/second-collector UI benchmark was not selected: it would measure large common/small Native input outside the ordinary parent, adding fixture architecture without10k live-Native proof. No such code/method was added. Actual Pi success remains open; no10k Native-source UI, speed quota, bothOS or final acceptance claim.

All-client preparation's installer stopped with invalid empty --client/exit2 because the invocation omitted required NATIVE_CLIENT=all; no Native ran. This is an invocation error, not product/upstream diagnosis. Next serial preparation corrects the SAME Dockerfile argument; no new method. Selected-client images/parity remain valid. Current88 Pi case is running under unchanged900s, no final report yet; no other Native/build is active.


## Pi continuation target and completed OC root-family

The finite snapshot guards' single changed Pi run338 ended incomplete at900s/outer124. It has no controller.json or A/B TUI buffers, so the exact blocked line and whether cleanup masked an earlier exception remain unknown. Sequentially emitted A-native/canonical-A establish preceding managed4 BEFORE explicit sync, reload/current SDK/worker preservation, A normal0/exact external cleanup and SDK context/loss stages. Selected private Linux data validates one completed B import of4 canonical/copied Native IDs, no unresolved creation; provider accepted2/no NEW. Parsing this Linux location on macOS initially false-rejected /tmp canonicalization; the owning Linux parser was used for classification instead. No corruption claim follows.

Selected diagnostics explicitly disclose saved portable history in a receiving context. B cwd is the state child of A cwd. Source passes target.launch_directory to A but target.path (an existing FILE) to B. Existing resolve_target intentionally uses FILE.parent as Native cwd. Thus the fixture's same-context saved-history prompt premise is not guaranteed; this is a concrete producer/consumer mismatch, not proof of the exact timeout line.

Proposed minimum correction uses the SAME directory argument for B as A, without product change or receiving-policy relaxation. Existing four-world PTY controls now execute the actual emitted B argv through real build_parser and resolve_target with configured state/record.json, then real Core prepare. Old FILE input yields4 cwd-mismatch REDs; the corrected directory preserves the real prompt, one approval/materialization, and selection/history/process zero-input refusals.176 focused checks, four Python3.12 checks and Ruff/format pass. Initial invalid test configuration/missing parent setup were repaired before the valid RED and are not causal product evidence. Known-import hold, prior copied context/provenance, NEW/three receiving turns/public sync-repeat/normal0 remain mandatory. Manager's spent88 allowance grants no further Pi run; direct affected review and concrete proposal precede any disposition.

Independently, corrected existing OC root-family254 passes1/exit0 with no private failure archive. Exact successful7df130 container was removed and absence verified. Existing root return/receiving/normal0/exact external-resource assertions passed. Earlier a75 incomplete outcome remains unchanged; four OC modes are still unexecuted and eligible under108. No broad client/OS/release qualification follows.


### Following OC launch/config failure

After network-none source/install115 and selected TEST/script parity, the filtered unexecuted OC cohort stops at its first launch/config node905:1test/1failure/exit1. Retained cases_controller256 asserts second-explicit run_exit0; actual1, forced_tuiFalse. First-explicit recorded Core0/backend alive and selected pending cancellation with unrelated pending preserved. These are scoped earlier-stage facts, not full node qualification.

Exact stoppeda18ad9a3f648 and native-opencode-unexecuted905.private remain preserved. Controller primary is AssertionError at launch_case256/module318. Selected work/explicit-second/diagnostics.log contains the static unconfirmed-launched-selection warning; it has no closed inner exception site. Failed-case TUI has no recognized traceback/history-conflict marker. Cause of unconfirmed capture is not established; no backend/version guess or next attempt. Manager/R1 receive the exact retained location for bounded assessment. Remaining three OC modes were not run.

R1 affected905c1716 found no concrete issue in the Pi directory-input correction. Manager02f915b9 authorizes one corrected same-node Pi verification after current source/helper/installed parity, with existing900s/mocks/turns and managed4-before-sync/receiving/choice/import/normal0 gates. Original338 remains incomplete, exact blocked line unknown.


### Corrected Pi directory run retains B startup primary

After115source/365TEST/7script/115installed parity,02f915b9's changed same-node905 fails1/exit1. Actual controller833 follows one saved-history yes with b.wait(idle), then current_session443 raises native_unavailable. That generic branch covers zero or multiple results; no ambiguity claim is supported. First closed discover fact is FileNotFoundError/errno2 at protocol._endpoint28, but its exact phase has not been proven. Actual A managed4 BEFOREsync, reload/current SDK/worker preservation, context edit, A0/exact external cleanup are retained positives. B was forced-9; provider2/no NEW receiving. Exact stoppedbca10a88981b and private controller remain retained. This establishes the intended same-context choice was reached, not a complete Pi pass. Pi route stops again; no next attempt or product/version cause inference.


### Unexecuted Codex ordinary and MCP modes

Current source115/TEST365/script7/installed115 parity precedes the filtered existing two modes. native-codex-unexecuted905 reports2tests/0failures/0errors/exit0/no private archive. Ordinary observations include actual queue/receiving, ordered history, zero-turn resume, two Native exits0/0/shared backend alive; MCP actual tool result/native0/fixed requests2/rejections0. Exact successful4b2d9316 was removed and absence verified. Original managed-composition outer pytest remainsF with scoped passed controller/capsule/offline projection evidence, not relabeled as a real corrected node pass. No replay of already passing controller or other clients occurred.


### Dedicated B startup predicate and owning publication control

Final905 descriptor selects verified copied B with no action endpoint. This postcleanup snapshot does not attest the exact failed lookup snapshot. Source state() calls current_session immediately after yes and only treats changed invalid-registration as pending. R1 fit: a dedicated B startup observer may wait for known import/action publication, not catch generic native_unavailable or declare map presence ready.

The TEST predicate reuses exact live Core PID/birth/argv/cwd/profile and history pin. It accepts only unchanged A addressing with exact expected canonical unresolved marker, then one verified B copied map with absent action fields as pending. Logical/SID/map/action mutation, process end and SDK errors refuse. Once socket is present, existing current SDK/own-child/profile/target checks must succeed and descriptor/pin recheck; no extra query/input/turn/budget/product state.

The existing real CLI/Core PTY consumer now pauses actual Core write_history at the already durable unresolved marker, observes actual data-only B, proves callback register(select=False) refuses unchanged, then uses real parent wait_registration discovery→CAS register→current revalidation for the owned Python frontend. No atomicJSON success/publication fake substitutes for that path. Actual old b.wait(idle) callsite reproduces native_unavailable before publication; corrected actual consumer reaches one current association after publication. Existing choice selection/history/birth negatives remain, plus distinct thirdSID/map/action/ended/SDK-error checks preserve failure and zero prepublication SDK queries.181 affected checks, nine Python3.12 controls and Ruff/format pass. Test owner-position/reason setup errors were corrected before the causal RED and are not product findings. Native905 remainsF; no further Pi attempt without manager disposition.


### OC actual-parent owning-dispatch control does not reproduce905

A bounded controlled check runs actual owned Python Unix-listener frontends and a separate owned backend, preserving real kernel peer PID/UID/birth, child_sockets, process entry, target/cwd and backend HOME association. Only Native backend origin capture is a controlled boundary (no persistent history). Actual OC Adapter.discover/current plus Core wait_registration/register capture correctly both before callback publication and after callback register(select=False) publication; a foreign callback refuses without descriptor rewrite.88 owning/parent checks, three Python3.12 controls and Ruff/format pass. An initial nonexistent helper import was test setup, not causal Native evidence.

No counterexample reproduces905's unconfirmed-parent result. Its generic warning cannot distinguish positive recipient mismatch, failed post-register comparison or child exit without capture. Native second run_exit1 staysF/STOP, not a backend/profile/version defect. Additional diagnostic disposition must retain that primary distinction before another attempt; no functional product patch or unchanged retry is justified by these passing controls.


### Exact candidate map before completed Core readback

Before spending manager74e23554's next same-node allowance, the actual Core control was strengthened to pause read_history after the durable candidate/map update.682's unresolved-is-None assertion gives1RED on this real intermediate state. The fixture now permits only matching canonical IDs, actual candidate SID, unchanged copied map/location and absent action endpoint to remain pending until Core finishes its verification. No SDK query or readiness follows from that candidate; changed/foreign/map/action/process/error paths still fail.181 affected checks/nine Python3.12 controls/Ruff pass. This is a controlled Core publication fact, not a retrospective905 cause claim or new Native pass.


### Canceled all-client preparation, selected Pi parity

The corrected existing Dockerfile build completed dependencies and Codex/Claude/OC/Pi provisioning, then AG download emitted no new phase for over14min. Bounded source inspection confirms existing download() has a200MiB byte bound and no wall timeout; no slow-versus-stalled conclusion is supported. Manager selected cancellation of only owned28724, retaining its log; exit130 and explicit build CANCELED/context canceled confirm cancellation. No image success, global prune, timeout/tool/downloader change or Native client invocation occurred during preparation. All-client build follows d76 product diagnostics when actually needed.

Already prepared selected Pi image still matches current source115/TEST365/script7/installed115 and loads actual a02 helper through the read-only same-path overlay. R1 refinement has no additional finding. The existing74e same-node Native allowance remains one corrected case, no added turns/query/policy/watchdog. No resulting Pi pass is claimed at this checkpoint.


### Pi a02 stops at unchanged-history pin

After current selected parity/R1 affected no finding,74e's one corrected same-node run cdd7778a8ca6 fails1/exit1. Private controller primary: HistoryConflict at controller893/wait_receiving362/ready316→history.check_pin1526. Actual A managed4 BEFOREsync/reload/current SDK/worker/context edit/A0/exact external cleanup pass; B forced-9, no NEW receiving. Pin mismatch's basis beyond the retained site remains unclassified, not a reason to reset/loosen the pin. Exact stopped container/private report are preserved; third current Pi failure is returned to manager for intervention, no next attempt. OC d76 diagnostics remains independent authorized work.


## Finite terminal capture diagnostics under d76

No OC905 product defect was reproduced. Manager d76 selects existing active Run diagnostics only. wait_registration now records static terminal-None reason and closed last caught exception at termination, rather than a recurring read transcript. No action/query/context/proof/file/schema or recipient outcome change. No raw exception message, Native SID/body/path is formatted; inactive calls remain silent and observer exceptions cannot replace original result. KeyboardInterrupt handling is unchanged.

Actual CLI Run entry naturally opens the existing private stream. Old source yields2RED/2P; correction plus owning parent/OC/diagnostics/periodic scope passes130. Active/inactive/observer-error/KeyboardInterrupt controls preserve Native call counts, original5/None and quiet stdout/stderr. No runtime store is created. Fresh coherent/package/installed parity and R1 review are pending before the one authorized same failed launch/config diagnostic; this is not a functional fix or prior cause claim.


## Current157 coherent/package result and preparation sequencing

Exact157 default7744P/32Native-deselected/220.95s; actual branch5577/6552=85.11904761904762%, combined90.2883%. Separate local macOSARM64 Python3.12 workflow7744P/32D/239.32s/same branch; globalRuff/403format/Native map pass. Fresh1.0.10 wheel/sdist offline29 pass under3.13 and3.12; all115 source/resource bytes match both artifacts. R1 affected157 has no additional issue. No actual OC diagnostic or new Pi pass follows from these results.

Manager7b permits current-wheel reuse in a fresh owned network-none prepared latest OC container, never an executed profile or shared-image mutation. Source/tests read-only and installed/source/helper parity precede the same d76 failed-node diagnostic. Base image1b61db93ea913a3c1538a75b6151615beafeb76117268ed7698a32ee13d9883f; current verified wheel5e08a193bbcf7ddcb7cee98850e54712fbeee004aae313a33d90e30567380a8b. This changes installation sequencing only; isolation/mocks900/cleanup/stop and final gates remain unchanged.


## OC d76 changed diagnostic outcome

Using7b's fresh owned network-none prepared-image/current-wheel sequencing,376a8166beef verifies wheel5e08a193... then installed/source115/scripts7/TEST365 and actual capture-helper parity before Native. native-opencode-capture157 reports1test/1failure/exit1, retained controller first-explicit0/second-explicit1 at cases_controller256. Selected explicit-second diagnostics records exactly terminal child_ended, with no closed last caught exception. This proves parent observation ended without capture but does not identify inner Unsupported/discovery cause or actual Native exit. No backend/version/timeout cause is inferred.

Exact stopped container/private evidence retained; manager/R1 notified and routeSTOP. No further OC attempt/product patch. Source157 coherent/package/source parity remains valid controlled evidence, not a functional Native fix or full gate pass.


## Qualified Pi import-loss publication

R1 cdd comparison confirms canonical4 event values unchanged and original A loss rows preserved; only actual B native_metadata10 (aggregate24→34) and projection added_model_usage_metadata2 are added. Exact failed-call timing remains unretained. Core intentionally publishes read omissions even when copied events are excluded, so carrying the unchanged approval index pin across this required import is invalid.

Under b788, the approval pin remains strict. The dedicated TEST observer now checks original events/physical segment bytes (snapshot hashes), original loss rows and all unrelated index fields. Only the known B row can appear, projection losses equal the existing pure Pi serializer, and its provisional source omissions must equal the ALREADY required B read after actual SDK readiness. That read is moved into the guard, not added; strict copied IDs/content/provenance/profile/owner checks move with it. Descriptor/map/common observation is rechecked around the read. No blanket pin reset, Native query/input/turn/budget/product/persistent-state change.

The existing Core PTY control now uses actual Pi Native serialization/file import/readback with nonzero omissions. It reproduces the same check_pin1526 before correction. Parent/callback publication proof remains real Core; source/codecs remain actual, Native SDK binding stays controlled. Positive counts one SDK observation/one required read. Independent original-loss, foreign-row, canonical event and during-read copied-map mutations refuse, alongside existing thirdSID/action/process/SDK/approval negatives.308 affected checks,13 Python3.12 controls and Ruff/format pass. Initial namespace wiring errors were test setup, not causal failures. No changed Native qualification follows yet; R1/parity and b788's single-case bound remain.


## Pi82e source-loss observation gap

The b788 changed run82e0fb354f49 verifies current wheel/source115/TEST365/script7/helpers, then fails1/exit1 at controller963→wait_receiving430→ready425→common351. B actual SDK/current and copied-ID/content/provenance guards passed before recorded-source-loss versus actual-read comparison; no NEW receiving or normalB, B forced-9. Exact container/private native-pi-losses5a retained and affected routeSTOP. No exact failed local loss DTO was retained.

R1 owning decode of final exported B bytes at its retained SDK leaf yields metadata10+context_entry1 versus recorded metadata10; final4 messages and originalA rows remain. This is a retained difference consistent with Native thinking-level context, not proof of failed-read value/timing. A controlled actual Core+Pi import appends a real thinking_level_change between import readback and receiving read, reproducing351. The same setup with normal checkpoint_running before receiving read passes; repeating checkpoint changes no snapshot/pin. Thus observation timing is a real semantic distinction, not a Core duplicate/replacement defect in this control (1RED/1P).

No guard correction/new Native follows yet. Proposed fresh-B bound uses pure serialize+decode source-loss baseline, recorded cumulative row and the existing actual read per reason; exact original rows/projection and all copied/profile guards remain. Underbaseline/overcount/unknown reasons must refuse, existing sync/repeat reaches current totals once. R1 fit and manager disposition precede any such change; no new wait/query/global policy.


## Fresh-B cumulative loss bound (db4e3da5)

Manager selects the smaller semantic correction instead of another wait. For this fresh imported B, existing pure serialize+DECODE establishes a source-loss baseline; the last cumulative B publication must be at least that baseline and no greater than the existing one actual read per reason. Unknown, underbaseline and overread counters refuse. Projection losses remain exact separately; original canonical/segments/rows, descriptor/map/child/profile and all content/SDK guards stay exact. No global cumulative policy, wait, Native query, new state or product change.

Actual Core+Pi thinking_level_change append makes the old equality RED; normal parent catch-up first passes and repeats unchanged. The bounded correction passes both orderings. Existing public sync/repeat then reaches actual B source totals once, with no duplicate events/losses; before sync no latest-metadata claim is made. The real API control also catches an unsupported new assertion: SyncResult.source identifies canonical provenance and source_omissions is aggregate, so it must not be relabeled as the current B source. Per-B authoritative row is compared with the moved receiving observation; aggregate omissions with actual common snapshot. Decoder missing keyword was setup, not causal evidence.

313 affected checks,18 Python3.12 controls and Ruff/format pass, including independent original-loss/foreign-row/canonical/map-during-read, unknown/lower/upper/projection, SDK/process and approval failures. Current product157/wheel bytes unchanged. R1/parity remain before db4's one changed same Native case;82e failure and timing uncertainty remain recorded.


## Pi bounded-loss full case actual PASS

After R1 c30 no additional issue and current-wheel/source115/TEST365/script7/active helper parity, db4's same managed-composition case native-pi-bounded-c30 reports1test/0failures/0errors/exit0/no private archive. All unchanged current SDK/receiving/prior context+NEW/provider3/history-prefix+union/loss catch-up+repeat/worker/normal A+B0/no forced oracles pass, including actual managed4 BEFORE first explicit sync. Exact successful6bf5ea00 removed and absence verified. Original338/905/cdd/82e remain failures with their limits; no failed local DTO timing or old cause is retroactively reconstructed.

This supplies the actual Pi parent publication/UI progress component selected by d462, composed with existing generated10k reader/Core and echo/source-isolation measurements; no10k live-Native UI/latency/bothOS or release-readiness claim. Pi MCP remains the necessary unexecuted node; no passing-case replay is needed.


### Necessary unexecuted Pi MCP PASS

Current wheel/source/scripts/tests parity precedes native-pi-mcp157:1test/0failures/0errors/exit0/no private archive. Public closed facts record actual tool result/nested discovery, Native/audited0, fixed mock2/reject0 and preview no writes. Disposable generated-project approval is not consent-menu coverage. Exact success e8971091 removed and absence verified. No managed-case replay or final-SHA/bothOS inference; source157 package/coherent scope unchanged.


## OC parent-publication-before-quit ordering (d13)

157 retained data has no timestamped parent-capture-at-quit or actual child exit status; no early-quit/root-mismatch cause is asserted retrospectively. Manager d13 selects existing normal-parent common history as the barrier before /exit. The node starts without history and uses no explicit sync; exact selectedSID/provenance/four receiving messages prove parent capture+read, whereas independent idle does not.

The TEST controller adds only read-only snapshot/pump under existing900 budget/two exact consistency refusals. Core/native PID birth, logical/SID/action selection, four distinct messages/roles/literals/provenance and existing startup/config/delivery/cancellation/resource/normal0 checks remain. No extra API query, turn, sync, side-store, receipt or product change.

Existing Unix frontend/backend scaffolding is reused with actual Core interactive. Callback/receiving precedes delayed parent observation: old immediate quit gives captureNone/no history; held child passes normal periodic publication then the actual barrier permits quit. Foreign current recipient cannot publish expected pair/overwrite descriptor. Removing the barrier reproduces1RED. Source/API response is controlled and cold-finalizer acknowledgement lies outside this no-persistent-origin control; it creates no events, which come from real checkpoint_running. Actual Native finalization remains mandatory in the unchanged node. Synchronous callback in Popen initially contended with the parent lock; asynchronous child timing fixed test setup, not a Native cause.

109 affected checks, six Python3.12 controls and Ruff/format pass. Current product157/wheel unchanged; R1/parity and d13's single-case bound precede any changed Native result.


## OC parent-ordering changed case actual PASS

After R1 affected556 no additional issue and current-wheel/source115/TEST365/script7/helper parity, d13's same failed launch/config node native-opencode-parent556 reports1test/0failures/0errors/exit0/no private archive. Existing four launches now require exact normal-parent common receiving history before quit; all startup/config/target/nested-directory/pending cancellation/Other preservation/resource/normal0 assertions pass unchanged. Exact successful d8d087306441 removed and absence verified. Original905/157 failures/timing limits remain; this is not a retrospective cause or final CI claim. Remaining send/cold/MCP nodes are necessary unexecuted scopes, no passing-case replay.


## OC remaining send watchdog: primary unavailable

Fresh owned5188cd6621f3 ran current157 installed/source115,365TEST and7script/helper parity, then existing send/cold/MCP filtered nodes with -x. Send stayed at public retirement until the unchanged900s watchdog ended124/TimeoutExpired (captured_cleanup_complete=true). Final public report `native-opencode-remaining157.json` is incomplete/provider-teardown; host log is0600. Exact stopped container is preserved. Expected `.private` archive is absent, so original controller report/current-view or worker observation is unavailable. Phase does not distinguish the receipt-transition loop from later exact-worker end waiting; no product/Native/cleanup cause or send receiving success is inferred. Cold/MCP did not run. Affected Native route STOP and manager/R1 intervention precedes another attempt or diagnostic change. No repeated unchanged run/new query/collector/watchdog change is authorized by this finding.


## c728 bounded send retention correction

Source and ownedPython control confirm a retention mechanism: custom counted_chat send hold waits on TASK013_RELEASE file, independently of provider.release event. A terminated controller may skip its release-finally; wrapper inner copy may complete then provider teardown waits before outer basetemp archive. No actual5188 timing/cause is inferred. Minimum wrapper cleanup releases SAME file after private copy/before provider teardown, best-effort without replacing primary. Real nested capture+held actual provider+SIGTERM under unchanged1s close: old release sequence1RED (-9 vs143), corrected143/handler restore/inner+outer archive/temp deletion. Copy-error control preserves143/outer facts and truthfully lacks failed inner copy.

Controller now atomically publishes SAME bounded0600 JSON/TUI at accepted actual receipt, after observed revocation/before original-worker-end wait, and BEGINfinally. Existing result/exit/cleanup assertions remain mandatory; early snapshot cannot count as pass. Old controller yields3RED for missing observations; corrected affected104P/global Ruff/403format. Test setup indentation/copy-error assertion/unused import repairs are not causal REDs. No new fields/logger/query/collector/watchdog/grace/product behavior; hardkill remains a capture limit. Exact5188 container/log retained; next diagnostic only under manager c728/R1/parity conditions.


## c728 changed SEND diagnostic: retained worker-wait boundary

Current2b2069b2/source157 wheel parity precedes exact fresh b13647321eeb. SAME900 SEND ends1failure/innerexit1 plus outer TimeoutExpired124/captured_cleanup_complete=true. New0700 `native-opencode-send2b.private` retains0600 controller/TUI and selected workspace before cleanup; known /tmp/native-junit.xml copied only from exact stopped container into private `/tmp/task108-send2b-selected` confirms parent NativeInterrupted. No raw content is published.

Actual partial controller records transition_native_api_attempts1 (only after real ACCEPTED assertion), actual_view_revoked_after_real_receipt=true (existing owning getter predicate), transition_cli_exit0; busy admitted0/provider counts1→1. No result/passed/worker-cleaned fields. Thus real receipt/view-transition/CLI completion reached; last durable boundary is before original worker PID-birth end wait, not the earlier view wait. Retained exact external timer UUID row runtime.state=running and descriptor selectedSID remains unchanged. Postcopy process liveness/old-death timing remains unknown; no parent cleanup/whole-send/Native0/history claim.

Source distinction for R1/manager: external CLI timer is not parent-created. Cheap worker_is_current checks actual recipient process/descriptor; a view route leaving root can retain frontend process and selected descriptor. Existing timer availability/timeout rules remain separate. Do not infer a product worker failure or automatic-death requirement from the stalled fixture gate. Return minimum exact fixture-resource cleanup versus required preservation semantics for disposition; no product edit/new SEND run from this observation. Original5188 cause remains unretained, not retroactively assigned. Cold/MCP independently eligible.


## Independent OC cold first-exit failure

Current2b/source157 installed/source115/365TEST/7script parity in fresh d1e8bd4ad3e9 precedes cold1F/exit1; -x leaves MCP unexecuted. Retained controller traceback identifies cold_controller362→finish_view266 (`assert code==0`). `first_exit` is assigned only after that function returns, so numeric failed status is absent. Actual API read/export and explicit CLI sync reached2canonical events first; this is not normal-parent capture proof. forced_tui=false/service-stop0; failed TUI includes /exit and no known Core capture/final-history/worker warning literal even after ANSI stripping. Drainer tail completeness/numeric child exit and causal reason remain unproved. No restart/import/repeat/fullcold pass, no speculative product/capture fix. Exact stopped container/archive retained; affected cold STOP pending bounded source/consumer assessment.


### Independent OC MCP actual PASS

Fresh current-wheel parity115/365/7 precedes native-opencode-mcp2b:1test/0failure/0error/exit0/no private archive. Observed tool result/nested discovery/native+audited0/mock2/reject0/preview no writes. Exact successful84004767b84d removed/absence verified. No consent-menu, SEND/cold or final-SHA/bothOS credit.


## 1fa SEND: external resource lifetime versus completed submission

R1/manager classify unconditional external1h timer-death wait unsupported when route has left root but actual registered frontend/descriptor survive. Revised TEST requires real postretirement owning send guard zero native_client/queue, preserving prior actual completed ACCEPTED0. Only actual original record/proof plus workerPIDbirth positiveTrue/False, still-live Nativefrontend and unchanged selected actions/history permit existing exact captured stop. Active original and positively ended original are separate; unknown/replaced/foreign/refused preserve/fail. This is explicit fixture cleanup, never parent retirement credit; after stop require original end/record absence and frontend/descriptor/common preservation. No product/query service/model turn added.

Actual Python worker publication/process/stop and actual Unix owning send consume the emitted controller block/helper:70 focused/70Python3.12 and574 broader affectedP/globalRuff403. Old2b source's existing AST retirement scope missed newcontextlib/write_private (4NameError setup failures), now corrected to known partial accepted count while unknown/same-root still cannot claim retirement. Initial Ruff unused-import/order failures are corrected, not product evidence. Native966a facts retain their actual scope; next SAME SEND run only under1fa/R1/parity.


### 1fa corrected SAME SEND actual PASS

After R1 0f3dd025 affected no issue and source157 current-wheel parity115/365/7/helper, native-opencode-send0f3 reports1test/0failure/0error/exit0/no private archive. All actual current controller/consumer assertions pass: completed idle/busy and exactly-one transition admission, real revoked-route zeroqueue, explicit exact external fixture cleanup, three exact inputs/receiving and normal TUI/backend0/no forced. Public summary contains no observation payload, so no raw/pass receipt is reconstructed. Exact success3f2739bd6ac7 removed/absence verified. Prior b136/5188 failure facts remain scoped; cold14dc is separate remaining work.


## 14dc cold normal-parent barrier and bounded exit evidence

Initial2 and resumed4 exact Native export events/prefix must now exist in common via normalparent BEFORE existing Sync. Observer retains captured Core/Native PIDbirth, selected logical/SID/action identity, provenance/IDs/payload and finite two consistency refusals; no additional API/turn. Actual Core+owning Unix frontend scaffold keeps earlyquit/held/foreign cases and exercises both source callsites before Sync. Resumed prelaunch read returns only already saved2 in this explicitly no-persistent-origin control, never the new pair; actual checkpoint_running publishes new2. Bypassed predicate2RED, corrected5P. Initial writer API argument errors were setup only.

Same first/second exit fields now save actual parent Core waitstatus before assert. After joining drainer, finite nonblocking reads retain at most existing1MiB tail before close; no EOFwait or extra input. Actual owned Python exit0/7, first/resumed field and late cleanup/write controls: old5RED/corrected5P with bounded final tail and nonzero primary preserved. No invented Nativechild status, new report field, collector/deadline/grace or source change. Broader581P/globalRuff403, ten Python3.12 lifecycle/exit controlsP; existing package157 reused within unchanged product. This does not establish originald1 cause; changed Native only under14dc/R1/parity.


## Cold98 first exit now0; plain preview oracle mismatch

Current98/source157 parity115/365/7 then exact77b7a2133a7b: initial parent common2 beforeSync and Core first_exit0 retained; old frontend/service end checks pass. Next cold_controller491 rejects actual plain-source --print0/nonempty stdout/empty stderr against expected5. Private descriptor has history_context/cwd, no import map; output matches ordinary Core materialization-plan wording (not selected actualSID reuse). Read.dry_run still forbids cold NativeCLI, while public --print may truthfully describe future materialization from saved common context. No claim yet that files/commands stayed unchanged: those existing assertions occur AFTER failed exit assertion and did not execute. Pending-import preview/refusal and real resume/sameSID/import recovery remain independent/unexecuted.

Cold route STOP, retain exact container/archive/initial boundedTUI. Proposal for assessment only: distinguish ordinary saved-source read-only materialization plan from known imported/copied-set hold using actual Core CLI controls; retain existing no-files/no-command/no-process/count comparisons and all cold restart/receiving/normal0. No blanket expected0 or product change inferred. Originald1 cause staysunknown.


## Independent cycle98: final physical-prefix assertion

Fresh allimage784/current157wheel/parity115/365/7 then cycle1F/exit1 at cycle_controller1159. Controller phases retain five initial closures (Core0/owner gone/lifecycle common/repeat) plus returningCodex completion and close0; main6/aux2/rejections0 at recorded scope, not wholecycle P. Guard demands after.events physical prefix==prior. Prior canonical-4 ten records retained; final canonical-5/native-5 exports are later than failed guard and absent. Current workspace is ephemeral/deleted by outer fixture, so actual after DTOs not available; no event loss/order/mutation product cause is proved.

Approved110 chronological union can interleave a newly observed earlier-clock event, independently of whether that happened here. Source/controlled-case assessment should preserve exact old ID/content/provenance and actual new Native pair, not assume append-only common order. Minimum diagnostic reuse is move existing already computed private exports before guard, not add query/collector or reconstruct missing RAM. Affected cycleSTOP/managerR1 disposition before edits/rerun. No retroactive missing-data inference from main count or passing earlier phases.


## fa650 plain-source preview consumer correction

Only the first ordinary-source preview oracle changes: actual exit0/emptyerr must print exact future materialization revision/current cwd lines, with no claimed existingSID. Normalize import_metadata and require no copied maps/unresolved candidate before this branch. Existing whole-file/dir/proof/Native-command/process checks remain after the plan assertion; pending-import child5 remains unchanged.

New actual CLI→Core prepare→existing Native consumer control runs the emitted source block once against a real owning cold reader/canonical store, forbids cold Native command, destination creation and prompt, and checks identical files/directories/mtimes/proof. Old first-preview5 consumer gives2RED (existing linux/darwin fixture modes), corrected plain0+pending5 controls4P; broader583P/4Python3.12/globalRuff403. Completed known-import unreadable-copy --print refusal retains its actual6; unresolved dry-run/child preview5 remains separate. Initial assumption import_metadata absent==None was a setup failure; normalized empty imports/unresolvedNone fixes it, no product policy change.

Current source157/wheel unchanged. Original98 readonly postassert checks remain unexecuted in that failed run; no retroclaim. Next Native only under fa650/R1/current parity. TASK108 Progress is compacted with all outcomes/decisions/source pointers preserved in this probe/Git; metadata/ACs/estimates/formal review/history untouched.


## Independent MCP/tmux switch: action DTO versus pane observation

Fresh allimage784/current157wheel/parity115/365/7 then exactc259d0542d07:1F/exit1. Retained controller firstClaude stage starting/registration-wait traceback mcp_switch328→tmux_switch167 (`native.endpoints.tmux_pane_id==pane.pane`). Current Claude owning Inbox producer supplies socket action endpoint; native association alone need not contain terminal-observation fields. No receiving/composition/exit success is inferred. Existing controlled failure observation reports current association, but original Native DTO was not serialized; do not invent its extra fields.

Source-level minimum proposal reuses already qualified Claude Scenario.owned_pane semantics: independently validate actual captured frontend PIDbirth/exe/UID/cwd/profile/ancestry env around existing TmuxTransport.discover_current, require exact captured private socket/pane and current foreground association, RAM-only endpoint merge in visible session. Preserve original Native action session/descriptor; forCodex first retain unique actual remoteTUI selection (backend is separate). No blind assignment from pane, terminal fallback, product/registry/matrix change. R1/manager disposition before edits/Native. Coldfa and cycle48e remain separate eligible source work.


## Colded third failure: profile negative combined assertion

R1fa ed664/current157 parity then exact98beb7ffc9f7: firstparent2/Core0, first plain FUTURE preview0 and ALL no-files/commands/process/proof assertions pass; repeated actual cold export/sync0/index unchanged/Native service absence also pass. New1F/exit1 at532 checks rejected.returncode5 AND no new native command after modifying managed service.env.OPENCODE_DB. Rejected stdout/exit/beforecommands not recorded in assertion args, so exact failing conjunct/result remains unavailable. Wrong database file is absent in retained selected workspace; native command log has two version/export pairs, not a replacement for per-call result.

Read source uses exact captured origin and explicit OPENCODE_DB for standalone READ, while profile.selected is used by owning mutation/launch paths. Potential contract distinction requires R1 assessment/actualCore causal control: historical source READ must not substitute data; receiving mutation must refuse mismatched bound profile before Native call. No decision/change from source alone. Three d1/98/ed failures trigger manager intervention; affectedcold STOP/no retry. Cyclical/MCP source scopes remain independently authorized.


## 386 bound historical READ versus receiving launch

Manager/R1 intervention confirms read.data_only/cold.transfer uses exact captured origin and forces selected OPENCODE_DB; ambient receiving service.env is not historical READ admission. Source fixture reuses exactly SAME two exports (no extra Native query): mutate ambient setting before them, require both sync0/added0/unchanged descriptor+index/no services/wrongDB, precise existing version/export delta. Same wrapper attests actual originalDB environment before export exec. SavedSID launch.plan then must raise exact receiving-profile mismatch before helper; profile/refusal field now attests that distinct launch guard, not an obsolete READ veto. Unsafe/corrupt/unavailable captured sources, fresh-write/profile and import holds remain tested.

Actual main/Core/emitted consumer with real fake-native file/DB/provenance, actual export environment and repeat plus launch negative: old READ-veto consumer2RED,12focused/12Python3.12/583 broaderP/globalRuff403. Fake standalone-writer config parent was missing versus actual initialized Native case and was fixed in setup; not a causal RED. Existing private error/assertion path includes result/command delta; no logger/schema/new files/product fallback. Earliered lost result/conjunct remains unknown. Next SAME Native only under386/R1/parity; no automatic repeated correction quota.


### 386 corrected SAME cold actual PASS

R1fe3 no additional issue/currentwheel+115/365/7/helper parity precede native-opencode-coldfe1test/0failure/0error/exit0/no private archive. Executed strict assertions prove initial/resumed parent history BEFOREsync, read-only plain preview, exact originalDB environment under receiving change, two noadded/repeat/indexdescriptor invariants, receiving launch refusal, once-only real candidate recovery/pending hold, sameSID old context+NEW/provenance and both normal0/resource cleanup. Public summary has no observation payload; no private pass facts reconstructed. Exact successca1e556420f4 removed/absence verified. Originald1/98/ed remain failures with their actual limits.

Postrun source scope cleanup restores original bytes of SAME CLI fixture wrapper after the two bound reads/receiving negative, preventing its temporary guard from constraining later imports into their own selected DB. Two actual main/Core/emitted-consumer controls prove wrapper restoration. The passing current case's later exports satisfied the prior stronger sameDB guard; no model/query/product change or successful-case replay follows. Affected R1 review covers source scope; historical Native result is not relabeled as a new execution.


## 298 actual pane observation separate from Native actions

Source visible_owner now receives actual target. Codex first retains unique exact fresh3/resume5 remoteTUI argv/exe/SID/socket (backend distinct), then observes THAT process environment. Both clients validate captured frontend/Native/pane PIDbirth/exe/UID/cwd/effective private profile/target/action/ancestor and unchanged pane identity around existing TmuxTransport discovery+foreground under prior15s Budget. Observed exact pane/socket merge only into RAM presentation copy; original Native action object/descriptor and prior SDK readiness remain unchanged. Canonical socket aliases compare actual resolved resource, never silently replace a foreign field. No product field/query/registry or tmux delivery fallback.

Existing real ownedPython/tmux control now begins with socket-only action DTO, checks actual discover/foreground, descriptor preservation and foreignpane/socket/stalePID/profile/during-observation TMUX refusal; restoring original field requirement gives1RED. Existing seven remote argv controls retain missing/ambiguous/foreign refusals.129affectedP/7Python3.12/globalRuff403 and existing explicit real-pane control1P; this is local controlled OS evidence, not actual Native-client/matrix qualification. _new_id argument and canonical mock address errors were test setup, not causal REDs. Next SAME MCPswitch only under298/R1/parity; originalc259 receiving/cause limits remain.


## MCP995 new descriptor/projection equality failure

995 sourceR1/current157 parity then exact1d8919039e30:1F/exit1/provider0 at visible_owner218 direct action_endpoints(harnessrecord)==action_endpoints(Native.endpoints), before transport discovery. Preceding actual PIDbirth/exe/UID/cwd/profile/ancestor/logicalSID checks pass within this observation. Actual failed endpoint maps not serialized; no changed Native action versus declared-context cause is assigned from final export.

Source current_session419 adds exactly prefixed fields from declared top-level tmux to Native.endpoints, while action_endpoints only removes history/sessionID. A valid Core-produced session can therefore fail this new equality even with matching actions. Minimum proposal compares exact registered harness actions plus ONLY actual declared top-level tmux projection (same existing Core semantics), preserves strict foreign/unknown-field/change refusal and independent real foreground pane verification; no broad prefix stripping/blind endpoint replacement. Actual Core→pane consumer control required. Spent298 route STOP; R1/manager disposition before another patch/Native. No SDK readiness/receiving/tool/normal0 success follows from profile checks alone.


## f1de exact Core presentation projection correction

Native equality now expects exact selected harness action map union ONLY fields from validated top-level tmux, same Core merge precedence. No startswith filtering or saved-origin/session normalization query. Real current_session produces declared-pane/socket-only DTO before real ownedPython/tmux attestation; previous equality fails causally, corrected path passes. Unknown action fields, changed/foreign top pane, profile/PID/socket/TMUX changes remain refusing; original DTO/descriptor unchanged. SAME existing controller.json privately receives bounded expected/actual/declared facts atomically before assertion,0600; observer failure cannot mask primary, public closed projection excludes them.166 focusedP +kernel1P/globalRuff403. Setup missing required tmux pane_id/adapter.name was fixed separately from causal RED. Product157/Native quota unchanged;995 actual failed maps remain unknown and originalF preserved. R1/current parity precede manager f1de ONE changed SAME MCP switch, not a pass claim.


## MCP969p actual external-worker oracle failure

969R1noissue/current parity then fresh9ccf3ff44fd1 gives1F/exit1 at mcp_switch412 worker-gone assertion. Earlier actual Claude pane qualification/tool+reply/idle and Core normal0/no forced/native+visible owner gone succeeded; full postexit canonical assertions follow failed line and remain uncredited. SAME private comparison maps match socket-only at captured observation. Worker failed value True versus None is not retained; no self-stop timing/cause claim. Phase0 timer CLI --save was external and created after parent restore; phase1 is real parent-created restored worker. Manager a2db7e7a authorizes only phase0 strict history-first/exact captured fixture cleanup, phase1 actual parent cleanup stays strict. New route STOP until causal controls/R1/parity; no product change. Exact failed container/archive preserved. Earlier420bf preflight failed obsolete cache-inclusive365 count BEFORE Native; corrected357 tracked-file count excludes generated caches,115+7+helper parity passed.

## 48e cycle chronological identity oracle correction

Actual Core two-import/return with earlier valid Native clock independently proves canonical display insertion while old IDs/full payload/provenance remain. Restoring former common physical-prefix guard causes1RED; current guard verifies copied Native IDs/digests, exact two new receiving IDs, full identity union and existing chronological order; supplemental literal multiplicity is not text dedup. Raw Native file prefix unchanged. Other source/projection rows stay exact; selected source metadata growth is reconciled by exact aggregate delta and existing public sync/index repeat. No independent upper-attestation from earlier readback is claimed. SAME computed after/readback DTOs are private bounded0600 before guard and removed on success, verified neutral exports afterward.13focused/13Python3.12/232broaderP/Ruff403; malformed identity/order/preservation/loss negatives and primary/privacy controls exercised. Setup append/string and SyncResult field errors fixed separately from causal RED. Original98 final after DTO absent, actual reorder/loss cause remains unknown. R1/parity then manager48e ONE same cycle900, no extra query/turn/framework or Native pass claim.


## Cycle22 actual PASS / a2db MCP timer lifetime correction

Cycle22ff/R1 no issue +fresh currentwheel/115product/7scripts/357trackedTEST/helper parity gives actual1P/exit0/no private archive. All six managed Native turns/normal0, chronological ID union/copied map/raw Native prefix/parent publication before sync/index repeat/loss-import/provider gates passed; public observations empty. Exact success77e207fcbf69 removed/absence verified. Original98 final DTO/cause unproven. Existing driver CID-file naming was corrected without changing retained old container/state.

MCP now separates external phase0 CLI timer from phase1 actual parent-restored timer. Both capture actual saved record/proof/recipient/definition while live; restored additionally requires actual current Core PPID/birth. Strict postexit USER+tool history precedes worker cleanup. Phase0 privately snapshots positive actual active/ended worker and ended Native, exact current record/proof, then only existing captured stop, preserving descriptor/history. Unknown/replaced/foreign/refused fail. Phase1 still requires real worker gone/rows[] after Core0, never calls fixture stop; labels distinguish external_fixture and parent_restored. Actual ownedPython saved worker with blocking interval-equivalent body reproduces former immediate-death assertion RED, verifies9 resource states; eight actual controller-history consumers enforce cleanup only after fullpair/provenance.123 broad/17Python3.12P/Ruff403 including existing real Core created_workers and actual recipient-end/self-stop controls. Missing test support import/namespace were setup errors fixed separately. No product/query/quota/grace change or969p liveness cause assigned. R1/parity then manager a2db ONE SAME MCP900 only.


### a2db reviewer UUID finding corrected

R1 found new process identity/Core parent was asserted but actual prior worker UUID was not compared, so be931's newUUID claim was unsupported. Current loop retains original phase0 record ID only in RAM; capture of parent-restored phase1 requires a different actual record UUID before owner/parent/cleanup credit. Existing actual published-worker consumer exercises reusedUUID refusal; removing comparison yields1RED.123 focused/17Python3.12P/globalRuff403. No new file/query/schema/authority. Full default be931 before this TEST-only assertion:7802P/32NativeD/220.19s,5580/6552branches85.1648%,combined90.3317. Product157 remains exact; full result is not relabeled as later test-tree execution. R1/parity still before a2db ONE SAME MCP900.


## MCP d7e actual strict postexit conversation failure / evidence gap

R1d7e no issue +fresh currentwheel/115source/7script/357trackedTEST/activehelper parity precede actual d75a6ea13515,1F/exit1 at mcp_switch508 postexit canonical conversation. Actual Claude pane, completed fixed tool/reply/idle then Core0/no forced/native+visible gone and saved definition unchanged precede failure. History-first correction prevents any worker cleanup before this assertion; phase1 Codex remains unexecuted. No whole-node pass/parent-restoration claim. Selected failure archive contains controller/provider requests only; computed afterevents and closed Native file were not exported, so ordering/missing/payload/owning-read cause is unknown. Failure remains unchanged and exact container/archive retained.

Source gap: existing capture_failure Claude metadata observer needs live owned Core, already ended here, and does not call closed-source retainer. Proposed minimum pending disposition: SAME bounded privatecontroller computed afterDTO BEFOREstrictguard +existing retain_closed_native_history for one exact endedClaude/source/home/after/baseline on assertion failure beforeworkspace cleanup. No additional Native query/input/policy/oracle waiver/newcollector. Return primary evidence/gap before another run; R1/manager notified. Existing source/resource artifact parity remains115 wheel/133 included sdist currentbytes, TEST/scripts excluded by existing build; full default be9317802P/85.1648branch and laterUUID123focused17Py312 scopes remain distinct.


## 9886/fbf minimum MCP failure-only evidence correction

Move unchanged strict message/tool/prefix/provenance guards into one controller method. BEFORE those checks, same existing private controller.json receives bounded computed prior/after event DTOs, Native DTO and current source/loss basis via atomic0600 replacement. No extra collection/SDK/API call. On assertion failure only, reuse existing retain_closed_native_history for exact positively ended Claude SID/cwd/HOME/path, stable regular-file read bounded4MiB, before workspace cleanup. Existing compatibility boundary/sessions support the retainer unchanged; R1 corrected earlier contrary warning and manager fbf adopted correction. No progress API revival/removal. Success drops DTO field and makes no transcript copy; public closed failure projection excludes raw fields, report/copy observer errors do not replace original assertion.

Actual Core owning final collector reads controlled complete Claude USER→toolcall→result→assistant graph once/no SDK/action RPC, then controller verifies strict message/tool IDs. Missing-message/toolpair and report/copy errors/unsafe source controls prove private retention through existing copy before temp deletion, exact primary and no foreign transcript bytes; existing bounds/stable-change negatives reused. Removing source retainer gives1RED;258 broad/14Python3.12P/globalRuff403. Initial method indentation/import setup errors fixed separately, no cause inference. Product157/current artifacts unchanged, d7e original missingDTO/source cause remains unknown. R1/parity then ONE SAME9886/fbf diagnostic900/mocks/quota; newF/incomplete/primary gap STOP.


## MCP be60 diagnostic outcome: populated Native graph versus empty common history

Current115/7/357/helpers/fresh wheel parity/R1be60 precede c50570f80ff9 actual1F/exit1 at unchanged postexit known-pair assertion. Existing controller retains exact computed after0/prior0/losses0; unchanged closed-source retainer copies selected Native bytes successfully. Pure owning codec replay over those49 records yields6 events (two MESSAGE, two TOOL_CALL, two TOOL_RESULT), exact controlled USER/reply, metadata39 and unsupported tool-result-block1 losses. No raw text/IDs/path/body copied into Git. This establishes a source/common difference at retained observations; it does not expose failed call timing or actual supervisor receipt/finalizer cause. Core0/native+visible gone precede failure; strict tool/common and worker cleanup/phase1 remain uncredited. Exact stopped container/archive retained, route STOP.

Bounded source-only candidate: supervisor captures actual tmux context in original receipt; an ordinary same-frontend socket-only register callback calls _registration_data which removes absent top-level tmux. closed_selection_guard compares current top-level tmux to receipt fields, can raise Superseded; finalize treats it as clean without reading. Actual be60 receipt tmux is unknown, so this is a proposed causal control/minimum owning READ guard assessment, not a proved run cause. R1/manager notified before further source edit/Native. Preserve action/profile/ended/source and descriptor CAS safety; no generic identity relaxation or new diagnostic framework proposed.


## 1c8 owning Inbox closed-read presentation correction

Actual ownedPython child, exact Claude USER/tool file and existing register callback reproduce source seam: captured Native retains tmux hints; same SID/socket/frontend callback with no presentation fields removes descriptor topTMUX. After actual child0, owning supervisor.finalize previously caught Superseded as cleanTrue and made zero file reads/common remained empty. This is a causal supported control, not proof of actual be60 receipt/drop timing.

Minimum product delta in closed_selection_guard makes captured-presentation equality conditional on endpoint-less legacy branch. Inbox-backed READ still requires full current descriptor CAS before/after observation/publication, original positively ended PID/birth, exact socket inode/peer/birth if present, opaque captured home/context/source/path, existing same-frontend clear SID behavior. No send/write admission, Native source fallback, new query/state or blanket Superseded handling. Same owning control now reads once/collects full USER/tool graph.139 affectedP/Ruff403 includes existing foreign frontend/endpoint/inode/peer/live/context/clear/read-option controls; extended during-read descriptor presentation change still refuses commit, endpoint-less legacy tmux mismatch/SID rejection retained. Product/package freshness now required before next Native.1c8 ONE unchanged case only after R1/coherent/fresh artifact/helper parity; be60 actual cause remains unknown.


### Current c5 coherent/distribution prerequisites

Frozen c5e9c9d8 product/TEST source: default7811P/32NativeD/228.59s, actual branch5583/6552=85.2106%, combined90.3577; globalRuff403 and Native requirement map pass. Fresh1.0.10 wheel/sdist offline29each on Python3.13 and3.12;115 current source/resource and133 included source/doc/metadata entries byte-equal, existing TEST/scripts exclusion unchanged. Current wheel daaf70f6d57e4617a9f920c1a8be9399b21a922433b2ef001b5ec93a877572ba. Logs `/tmp/task108-c5e-final-default.txt`, `/tmp/task108-c5e-final-coverage.json`, `/tmp/task108-c5e-{build,dist313,dist312}.txt`. R1c5 affected no issue. These satisfy local prerequisites, not actual MCP/bothOS/hostedCI/readiness; next ONE1c8 SAME Native after image/helper115 parity.


## Current c5 Native MCP/tmux PASS and local handoff

After c5 exact full7811P/85.2106branch, R1 no issue and fresh distributions29each/3.12+3.13, SAME authorized1c8 Native case passes1test/exit0 with current wheel115/7/357+active helper parity. One closed public observation confirms real Claude/Codex tool results, managed switch/startup defaults/actual tmux, exits[0,0], canonical preservation, fixture tool approval/trust, saved timer restored/removed, stable logical ID/changed Native association/stale worker refusal. Consent-menu coverage remainsfalse. Existing strict consumer assertions qualify actual phase0 USER/tool history before exact external fixture cleanup and phase1 actual Core parent/different UUID/normal0 worker cleanup; no private pass data reconstructed. Exact successfuld0fdcaf989dc removed/absence verified; no private archive. Initial peer notice said observations[] and was immediately corrected to actual one closed observation.

Earlier be60/d7e/969p/995/c259 remain failed with their recorded limits; the controlled callback-drop reproduction does not establish actual prior receipt/drop timing. Current local Native scopes are qualified at tested revisions, with original Codex outer pytest failure/offline projection explicitly separate from real CI pass. Manager delivery still owns bothOS/four cells/seven jobs/three exact-final-SHA greens/build/readiness/spec/tag/publication. Task progress compacted to current outcomes/limits/next action, preserving task metadata/estimates/formal history and linking existing Git/probe evidence. No active owned Native/build handle or new execution permission.


### Initial readiness submission

Manager requested normal108 readiness handoff after local qualification. Final499 tracked product/test/doc/script/workflow bytes equal HEAD and five tree groups equal tested c5; current package/source parity remains exact. Product/tests/workflows/docs frozen, local AC1–3 checked, hosted/bothOS/CI/build/readiness/delivery gates explicitly open. Original Codex outer failure/offline projection limit preserved. Task moved once to review/.unassigned with three current links rebased, estimates/formal history preserved. No active owned Native/build handle; private exact failed archives/containers retained, successful exact resources removed. This is readiness submission, not release acceptance or delivery.


## Hosted52024026192 signal failure: TEST callback lifetime correction

Selected Linux3.12 log `/tmp/task108-ci52024026192-python312.txt` shows run_program.py callback register→session661 owner_changed BEFORE capture/sleep/os.kill, so actual child1/Core1 did not exercise signal143. It did not demonstrate a product signal remap error. Deterministic real parent/child interleaving uses only existing release flock/capture resources and register's existing preparation seam: child captures old descriptor, parent actual RunHarness discovery and original wait_registration publish/capture the actual PID/birth, then release child into CAS refusal. Both same-selection and explicit foreign-replacement variants reproduce1 versus143 (2RED); foreign bytes cannot be overwritten.

The simulated Native implemented an optional callback inline, incorrectly making its failure a Native crash. Minimum TEST-only correction catches only owner_changed, records refusal without retry/reselect/success claim, then continues Native lifetime. Both variants now reach real os.kill(SIGTERM), actual Popen -SIGTERM and Core143; malformed registration still propagates child1/no capture before signal. Product CAS remains exact and rejects the same race; no product code/workflow/docs/dependency/signal mapping changed. Existing child-init lease/short-life and replacement/launch oracles remain.

89 affected lifecycle/launch/handoff/diagnostics and6 MCP stdio caller checks pass;3 focused Python3.12 macOS and3 isolated actual Linux Python3.12 checks pass under existing fresh network-none recipe/current c5 wheel,115/7/357/current helper parity. No Native clients or owner profiles used. Exact controlled success26a6dc9610f7 removed/absence verified; no active handle. Ruff403 passes. Full c5/Native/package evidence retained only at original scope; this is not a new full suite or hosted green. R1 correction review/manager exact-SHA CI required.


## Hosted macOS process-recognition and separate Linux Native findings

Hosted52024026192 macOS3.12 produced27 failures: nine run/setup/lifecycle, two current-helper positives, and16 Pi PTY guards comparing requested argv with observed argv. The log does not retain actual executable/argv pairs. Real local Framework3.15 has a distinct configured bin launcher versus kernel Python.app image/argv0; the actual trusted Framework parent→Framework child reproducer makes all four old recognizers refuse. This demonstrates the mechanism, not the exact hosted3.12 observation (that interpreter is unavailable locally).

`framework_process_control.py` runs from works with the approved uv environment and an explicit installed Framework interpreter. `--baseline` reads only the selected pre-correction functions at a48f9fdd; all four actual process recognizers refuse. Current code accepts all four, and forged argv0 is still refused for Run/Pi. Launch argv and installed_invocation remain unchanged. Each TEST consumer obtains expected runtime image from its trusted captured Core/controller, requires that exact child image and full requested entry tail, and permits argv0 only as the requested launcher or that image. PID/birth, UID, cwd, profile, target, parent/ancestry and selection checks stay independent. No shared matcher, version/basename allowlist or product change.

Checks:23 real helper positive/foreign target/profile/cwd/SID/birth/duplicate/ended/forged-argv0/extra-entry controls;18 existing Pi real-Core PTY controls;76 unchanged run/setup lifecycle checks including expected concurrent6, child-init, short-life and ordinary bounded wait all pass. Controlled loss of an actual positive Run discovery reproduces both ordinary-wait failures; concurrent launch returned1 rather than hosted0, so the exact hosted lease mechanism is still unproved. Initial forged argv0 outside the interpreter installation could not initialize standalone Python; using a distinct argv0 beside the configured launcher establishes the intended live-child negative without changing invocation policy. Logs `/tmp/task108-framework-{baseline-complete,current-complete,helper-guards,lifecycle,pi-focused}.txt`; no actual Native clients executed.

Linux Native hosted outcomes remain separate: Codex3P includes the corrected actual outer node; OC5P/Pi2P/foundation/cycle2P are scoped. Claude ordinary/imported failed whole current-session/descriptor equality guards, not the diagnostic closed-UI user-block flag; exact failed DTO deltas are unavailable. A bounded owning metadata-enrichment control is required before the approved recipient-comparison correction. AG900/root-15 report only identifies watchdog cleanup, with no delivery cause or raw private source. Marked MCP stdio EOF case has no retained pane statuses; its synthetic discovery ignores actual new-window launch/current SID and returns the unrelated static owner. Actual MCP/window causal reproduction is required before changing that TEST adapter. No timeout, recipient, publication or history oracle is relaxed; no unchanged retry/Native run is authorized by these observations.


## Hosted Claude comparison guards: actual callback metadata versus recipient

Source attribution is exact: ordinary1551 whole current NativeSession equality and imported inherited1510 whole descriptor equality, not the preceding diagnostic UI flag. Their failed DTO deltas remain unavailable. A real local Inbox peer/owning Adapter.current_session plus actual register(select=False) callback demonstrates an allowed difference: same original process/birth/SID/cwd/HOME/socket, known history coordinates added, optional top-level tmux presentation dropped. The corrected real callback occurs between observations, not inside a current_session CAS; the old message consumer refuses at its descriptor equality (baseline1RED). The captured and refreshed Native DTOs also genuinely differ in terminal hints. This is a demonstrated TEST contract coupling, not retrospective proof of the hosted failed delta.

Only the two affected consumer methods now use existing same_native_recipient, exact non-presentation action map, captured/observed owning read_context HOME and cwd, unchanged runtime context and live original process. Descriptor comparison removes declared history fields and optional top-level tmux presentation only; logical ID, harness, SID, exact socket-only actions, unknown fields, user configuration and trigger definitions remain strict. Existing view/owned-pane checks still independently qualify actual frontend/private pane before one SEND; before/after selection rechecks remain. No product guard, SDK query, retry or input count changes.

Last computed expected/actual Native and descriptor facts overwrite the existing private owned-controller.json atomically0600 before assertions; bounded fields, no growing list, observer failure cannot mask recipient refusal or success. Existing closed failure projection excludes these fields. Controls retain foreign process/SID/socket/context/target/profile/unknown-action refusal and single-send semantics; actual peer receives no frame during discovery. Focused owning/caller results and privacy/error controls are linked in task Progress. Product c5 remains unchanged. Manager01bb permits only the two failing ordinary/imported Native nodes after R1/current-source/helper/install parity, not passing direct/MCP replay; no new Native executed in this checkpoint.


## Hosted MCP stdio windows: synthetic discovery and exact Framework image

The existing controlled real MCP→tmux→Core window node reproduces its ten-second EOF timeout when the synthetic adapter always returns owner.json/owned-synthetic. Its own launched new-owned child is unrelated to that static source; no product association guard is relaxed. Minimum TEST fix retains actual launched plan and trusted Core identity in that Core's RAM only, then validates the actual launch child and subsequent current lookup against PID/birth, exact image, requested/runtime argv0 plus full entry tail, UID/cwd/HOME/test root/target/config/SID and actual parent. No persistent owner record, SID-only fallback, process census or owner.json overwrite. Static owned-synthetic mode remains for other facade tests. Foreign SID/birth/target/profile/entry states cannot borrow it. The identical real window node now exits normally; all13 existing/new MCP checks pass, including six direct actual-child current/foreign controls, without extending the ten-second budget. Last already queried pane states now accompany future timeout failures; the original failed states remain unretained.

Separately, exact hosted macOS Native log667–672 supplies the Framework3.12 kernel Python.app image versus requested bin/python3.12 mismatch in this same test's executable assertion. This upgrades that surface from a3.15 local analogue to an actual hosted counterexample; it does not identify other timeout causes. The assertion now uses this trusted controller's actual runtime image, exact argv0 alternatives and all existing complete-entry/profile/target/ancestry/process rechecks. Launch argv unchanged. Logs `/tmp/task108-mcp-window-{red,green,all,sdk}.txt`; product c5 and package bytes unchanged. These are synthetic Python/tmux controls, not a replay of real client qualification.

Hosted52024026192 is terminal failed, all seven jobs complete. Additional macOS Native scopes: OC5P/AG3P/Pi MCP P/Codex MCP P/cycle2P are retained separately; Pi managed reaches the same argv guard, Codex two failed scopes include900 watchdog, Claude imported call incomplete900 with no primary cause. Do not assign those timeouts to the demonstrated matcher or change their history/normal-exit assertions. Linux AG delivery remains900 with cleanup-only evidence; the minimum authorized retention correction is separate. No active CI watch or Native handle is owned here.


## b5f AG last-stage retention through nested interruption

AG's existing report.stage transitions already identify meaningful controller boundaries; the original file was written only after actor/provider cleanup, and the capsule's copy was after run_audited_client returned. Public capture-cleanup-complete therefore could survive while the last actual stage/error was lost. No delivery cause is established from the earlier900 report.

The controller now atomically replaces the SAME0600 private controller.json at those existing transitions and BEGIN-finally, before provider/actor cleanup. It retains existing fields only, bounds2MiB, and observer errors cannot replace the primary. Final ordinary publication remains required. Capsule's SAME evidence→observations copy now executes once in finally inside the original TemporaryDirectory lifetime, preserving any active BaseException on copy failure; successful ordinary execution still needs its observations for existing oracles. No public phase/schema/allowlist, SDK query, input, collector, handler, one-second grace or deadline changed.

Two actual ownedPython nested capture TERM controls use the real runner signal handler→capsule.exercise→Processes.capture lifetime, held child and unchanged TERM/one-second cleanup. They preserve143/restored handlers, original laststage privately through both copies before temporary deletion (or truthful missing copy on observer error), with public PRIVATE exclusion. An actual controller.main preparation failure separately proves its initial stage and closed OSError saved BEFORE a later cleanup error; no raw error text is saved. Bounds preserve prior bytes, ordinary success/failure copy once, and old capsule interruption bypass reproduces2RED versus2 ordinaryP. Eight focused/118 affected retention+AG caller checks pass/Ruff. This is controlled Python evidence, not a guarantee after SIGKILL or actual earlier watchdog ordering/cause. Logs `/tmp/task108-ag-retention-{baseline,nested,affected}.txt`. Managerb5 permits ONE failed Linux delivery diagnostic only after R1/current helper/install parity; no real AG client run in this checkpoint.


### Combined default / partial sys stand-in correction

First combined default at6f08 gives7835P/3F/32NativeD (226.18s). All three failures are the existing AG protocol capture projection test's partial sys stand-in missing exc_info, now used by capsule finally to preserve an active primary. Supply the real sys.exc_info in that TEST stand-in; all original phase/root-exit/public-private projection assertions remain unchanged.209 affected protocol+retention checks pass. No product, source matcher, Native policy, timer or result mapping changes; no full-green claim from the failed run. Targeted Python3.12 already passed161 exact run/setup/helper/Pi PTY/MCP-window/retention checks (43.72s); its standalone interpreter does not substitute for exact Framework hosted qualification. Full coherent repeat is necessary after this concrete failure, before Native.


### Corrected coherent candidate aefcab2c

Exact default7838P/32NativeD/225.29s; actual branch5583/6552=85.2106%, combined90.3577. `/tmp/task108-hosted-corrections-final-{default.txt,coverage.json}`. Global Ruff/403-format/Native requirement map pass. Targeted standalone Python3.12 passed161 current process/lifecycle/PTY/MCP-window/retention checks; the corrected protocol stand-in also passes its three cases under3.12. This is not exact Framework3.12 hosted qualification. Prior6f08 default7835P/3F remains failed; no relabel.

Product source tree still byte-identical to c5; verified wheel SHA remainsdaaf70f6d57e4617a9f920c1a8be9399b21a922433b2ef001b5ec93a877572ba, so existing fresh offline29 distributions/source115/package provenance are reused within unchanged product scope. R1 affected checks forf66/b3/3990/6f08 report no concrete issue. Next only the already authorized filtered Claude ordinary/imported pair and failed LinuxAG delivery diagnostic, each fresh owned container/current wheel+read-only helpers/source parity before Native, existing900s/mocks/quotas/no paid inference. NewF/incomplete/missingprimary stops that route; no other passing case replay or hosted-readiness claim.


## Current authorized Native verification and admission-control limit

After corrected coherent7838P/85.2106% branch, R1 affected no-findings and unchanged verified c5 wheel, fresh network-none all-image containers install that exact wheel, verify115 source/resource entries and installed/current helpers before the selected existing900s routes. Claude ordinary/imported:2P/2othernodes deselected/exit0 (13.84s), no private success archive; original strict receiving/history/normal-exit assertions remain. AG delivery:1P/2othernodes deselected/exit0 (13.46s), with closed public8 canonical events plus2 displayed trigger events, final normal-exit history/Native-Core/loss equality true. Only authorized failed scopes ran; no passing direct/MCP/root/config replay or input/quota change. Public reports are `claude-hosted-b3dc.json` and `antigravity-hosted-6f08.json` under the existing report root. Exact successful containersa6ef081ed90e/e5c143410c17 were positively exited0, removed, and absence verified. No active owned handle. Earlier hosted failures/timeouts remain unchanged; these passes do not identify their original ordering/cause.

The independent lease control now establishes the admission mechanism rather than relying on a changed final status. `discovery_admission_control.py` runs the original concurrent-launch test unchanged and deliberately refuses only genuine positive owning SDK results AFTER checking the actual owner is live. Existing Native-spawn instrumentation observes two real Popen children and three planning calls; expected6 is lost. The positive unchanged test still requires6/one plan/normal0 in coherent and3.12 runs. The controlled relaunch returns1, not the unretained hosted0, so that exact final-status difference remains unknown. Earlier instrument setup imported pytest's test module under another package name and observed no injected refusal; it is not causal evidence. A subsequent plan-only count could not attest children until the existing Native-spawn seam was observed. No deadline/status assertion or product admission guard changed. This separates demonstrated loss-of-discovery admission and ordinary-wait mechanisms from unproved historical attribution.

All source changes for this hosted return are TEST-only:486 optional callback lifetime;f66 trusted image recognition;b3 recipient versus history/presentation;3990 actual window/current discovery;6f08 AG last-stage retention;aef partial sys stand-in. Product/docs/workflows/package configuration stay atc5. Final local evidence is scoped, not hosted green/three-final-SHA stability/formal108 acceptance. Correction returns directly to original R1; manager owns subsequent corrected-source CI and remaining readiness/delivery.


### Confirmed-live guard wording

Manager/R1 clarified current002R4: positive matched live Native evidence blocks takeover; unconfirmed/Unsupported addressing is intentionally not a permanent launch veto. The deliberate refusal control demonstrates a lost TEST input, not a missing product lifetime lease. No lock/owner proof/retry is added. The existing portable test is renamed to `test_confirmed_live_session_blocks_concurrent_launch_and_allows_child_init`; only its name/comment and the probe selector change. Its exact6/one plan/child-init/normal0 oracles remain; focused Python3.13 and3.12 each pass1. Full7838/sourceaefcab2c and actual Native passes remain adequate unchanged behavior evidence, not a new full run after the literal name change. Exact hosted0 versus controlled1 stays unknown and final corrected-source hosted execution remains required.


## Second hosted macOS return: bounded diagnostics and chronological identities

CI52033089046 is terminal5/7P: lint/all Linux portable/FULL Linux Native pass. Mac portable30F and window EOF1:1/1:1 remain unqualified; Mac client positives remain scoped. Claude ordinary/imported controller458 is the composite history guard, direct116 is literal /exit echo before Enter. Postcleanup metadata absence does not explain either. No raw failed DTO/frame is available; old failed conjuncts and lease0-versus-controlled1 remain unknown. Manager b508837b/53d7fdf3 select this minimum TEST packet and one later combined hosted run after readiness, not another local Native run.

Actual Framework3.15 private venv parent→child reproducer passes all four current recognizers (`/tmp/task108-framework-venv-{observation,consumers}.txt`); this withdraws the speculative resolved-bin mismatch. Exact hosted Framework3.12 is unavailable. No matcher/launch argv changed. RunHarness and owned MCP discovery append only finite static predicate/closed caught-error categories to existing Unsupported.reason, first/last finite RunHarness repr only. Actual held child getter tracing proves the identical seven ordered getters for positive and refused observations, first refusal survives later failures, and no raw HOME/SID/body/path/PID enters reasons. No query/logger/file/schema is added. The real partial subprocess stand-in now supplies TimeoutExpired; deliberate absent capture remains Core1 with real child0, rather than AttributeError masking it (baseline1RED, current1P). Logs `/tmp/task108-mac-diagnostic-queries.txt`, `/tmp/task108-partial-subprocess-baseline.txt`.

`tests/unit/test_claude_native_context.py::test_owning_file_core_union_qualifies_pair_by_identity_not_common_tail` uses actual selected Claude JSONL→owning Adapter.read_history→Core HistoryStore collection. Existing2026 pair plus actual2025 additions preserve all prior full IDs/content/provenance and raw Native prefix while chronological common storage places the additions earlier. Same-source and different-source controls make the old closed consumer2RED (`/tmp/task108-claude-identity-baseline.txt`) and current consumer2P. Snapshot.source is the last chronological event, not proof of the newly receiving SID; receiving provenance is validated on the exact new pair instead. Current consumer preserves priorID→fullDTO equality, unique IDs, exactly2new IDs and existing chronological_union/dependency order with strict original Inbox USER envelope/literal reply/source checks. Seven distinct missing/mutation/duplicate/extra/source/content/order controls refuse;9P log `/tmp/task108-claude-identity-union.txt`. Native physical byte-prefix checks remain. Imported report/consumer labels truthfully name identity preservation. This establishes a stale TEST contract, not the unretained hosted failed conjunct.

Direct Inbox retains strict /exit echo and subsequent fresh Enter predicate. It caches only the already computed frame/output, reuses SAME last-frame.txt/terminal.bin/controller.json before cleanup, bounds1MiB/2MiB and0600, and records original closed traceback location. No additional screen/SDK call/input/deadline. Four actual run-consumer outcomes distinguish success, echo refusal, observer failure and later cleanup failure; primary identity survives, cleanup facts remain separate and public projection excludes private output. Previous run method produces3RED/1successP (`/tmp/task108-direct-exit-baseline.txt`); current4P. This is diagnostic retention only, not an echo/UI fix or a guarantee after hardkill.

Affected Claude197P (`/tmp/task108-claude-mac-affected.txt`), broader287P/1marked NativeD (`/tmp/task108-mac-correction-affected.txt`), global Ruff/403format and Native requirement map pass. Frozenfa2e1fde coherent default7852P/32NativeD/224.96s, actual branches5583/6552=85.2106% (combined90.3577%); standalone3.12 affected276P/1markedD/34.58s and separate actual ownedPython/MCP/tmux window1P/1.58s under the unchanged ten-second limit. Logs `/tmp/task108-mac-diagnostic-{final-default.txt,final-coverage.json,py312.txt,window.txt}`. R1 affected source feedback found no concrete issue; formal corrected-source readiness remains separate. Live tracked product/config/docs/workflows and their Git trees equal c5, TEST tree staysfa2e1fde. No active owned test/Native/build/watch handle remains. Subsequent submission changes only task/probe evidence, not tested code. Product c5/config/packages unchanged; fresh distribution29/source115 evidence remains applicable. No App Native, CI push/watch or owner-profile operation occurred. Recall uses existing native-oracle-contract/result-retention lessons; capture none because no novel historical cause is established.


## Current parent-image assumption versus exact owned synthetic child

CI52076236837 macOS finite first refusal is image in Run/MCP; this narrows the predicate but does not reveal both observed paths. NORM-001 assessment finds no approved oracle requiring a planned Python child to have the CURRENT parent kernel image. Actual captured launch/current PID/birth, full planned entry/config/profile/target/SID and MCP exact Core parent/birth already bind this synthetic source. Removing the cross-process equality loses only rejection of an exact owned child using a different runtime while satisfying those coordinates; actual product/Native helper identity checks remain untouched. No resolver/family/allowlist/registry or invocation change is added. Existing argv0 consistency uses requested launcher OR the captured child kernel image, and existing child-image stability remains.

`owned_python_child_control.py` runs from works with uv and an explicit already installed Framework interpreter. An actual owned Framework parent launches the planned standard Python child with a different kernel image. The same existing Run/MCP discovery functions reject both at image using `--baseline`60fbf083, and accept both current; actual foreign-origin/extra-entry/HOME/SID controls refuse. This is a supported synthetic-model counterexample, not reconstruction of hosted executable paths. Logs `/tmp/task108-different-image-child-{red,green}.txt`;90 affected run/setup/MCP checks pass (1markedD) in `/tmp/task108-owned-child-affected.txt`. Initial control setup had wrong local import/config coordinates; those setup failures were corrected before the cited owning RED/green, not attributed to runtime behavior. No actual client/provider/UI was run.

The same hosted run is terminal4/7P. Other blockers remain separate: Linux OC240 env/error-row composite, AG public sync6 despite4saved/read, MCP switch234 declared/cached action mismatch. Raw failure maps/rows/command cause remain unavailable. Exact latest Mac Claude guards are ordinary/import1860 two-new-ID cardinality and direct465 Inbox USER envelope; old echo failure remains historical. Cardinality/envelope/status/action requirements remain intact. Normal targeted source/control corrections and bounded existing count/bool evidence are underway; no new Native/CI authorization follows.


### Measured Claude counts/envelope predicates and actual MCP callback control

Latest Mac ordinary/import1860 is len(added)==2; direct465 is Inbox USER envelope. Original values remain unretained. The same actual guards now retain bounded integer counts and finite booleans in existing failure_observation, including source chronology/identity preservation and separate envelope payload/prefix/suffix comparisons. No raw USER/body/IDs/hash/length/path is public. Fixed expected envelope constants and inbox_user decision remain identical; diagnostics use those same constants. Actual owning file/Core controls distinguish0 versus>2 additions and identity corruption. Direct's same actual pair helper emits Message/USER/payload/length-match/digest-match facts; controlled expected bytes exercise the same strict positive decision, without claiming actual App envelope qualification. Existing artifact/stdout/incomplete projection controls retain types/bounds/privacy; observer failure cannot replace the primary.381 affectedP in `/tmp/task108-claude-measured-affected.txt`; no new App Native run.

Actual existing current_session→ownedPython/private tmux pane plus same-child register(select=False) drops topTMUX without changing action socket/SID/owner. Old234 exact cached-map equality refuses (`/tmp/task108-mcp-declaration-red.txt`,1RED). The minimum TEST correction keeps exact nonpresentation action maps, separating ONLY literal tmux_socket/tmux_pane_id; every cached/selected/declared hint independently matches actual qualified pane/socket/env/foreground. Unknown actions remain extra/refuse. First/second logical/harness/SID/actions/declaredtop projections are identical within the one observation; actual add/drop during it refuses. Before-call actual callback drop/add qualifies, and foreign cached hint, selected harness hint even if declaredtop overrides it, foreign top/pane/socket/profile/stale process/unknown action all refuse. Same real control1P (`/tmp/task108-mcp-declaration-green.txt`),78 affectedP/4markedD (`/tmp/task108-mcp-declaration-affected.txt`), Ruff pass. Actual hosted234 maps remain unknown. No new SDK query, registry, product guard, budget or input change. Other OC/AG failure boundaries remain separate/open.

R1 affected review found that declared-top unknown keys could be omitted by the new action partition. The narrow correction explicitly rejects declared top keys outside pane_id/socket and adds that exact before-call negative to the same actual pane control.1P log `/tmp/task108-mcp-declaration-unknown.txt`; no action, SDK, query or presentation wildcard expansion. Other earlier scope/results remain distinct.


### OC actual launch conjunction and AG ordinary CLI error suppression

OC cases240 joined env==before and no error rows; no failed conjunct is retained from hosted. The actual consumer now captures SAME computed rows once, emits only bounded count/equality facts, atomically replaces SAME0600 private controller before separate unchanged assertions, and suppresses only observer failures. Existing cases.jsonl already holds the private Native error rows; no extra query/collector is added. Real public prepare-helper execution→actual extracted guard qualifies unchanged caller environment; a changed caller map and actual rejected owning-helper result at the controlled Native row boundary independently refuse. Private/public omission, observer-primary and no descriptor/enrollment checks pass.127 affectedP (`/tmp/task108-oc-configuration-affected.txt`); no historical conjunct/cause inference.

AG source CLI109 emits inner code/message only for existing verbose/json/hook; ordinary error_message hides it. The former two-status5 parser could not distinguish a sync6 conflict, so code0 is absence of retained detail, not absence of an error. SAME nested sync and repeat now add existing --verbose, preserving command count/timeout/env/target/required0/index-noop. Only closed enum history_conflict and exact static event-identity-conflict predicate are added to existing command facts; arbitrary detail/path remains unknown and is never public. No logger/context/service/product change or status retry.

Actual emitted call arguments feed controller.call→actual cli.main→Core full source read/writer. Initial/repeat success remains0 and index unchanged, one owning read per command. Deliberate actual Native same-ID payload mutation produces6 under both default and verbose, preserves descriptor/common/Native bytes, and the verbose captured result yields the closed conflict enum/predicate while default remains generic/unknown. Wrong status/malformed/unknown detail stay closed. This is a controlled conflict diagnostic, not proof that hosted AG hit the same predicate.212 owning/callerP (`/tmp/task108-ag-sync-affected.txt`), including focused21 before source-argument integration; product c5 unchanged. No App Native or CI run is authorized/executed at this checkpoint.


### Frozen combined returned-source candidate9e94401b

Coherent default7863P/32NativeD/227.28s, actual branches5583/6552=85.2106% (combined90.3577%). Standalone3.12 targeted311P/1markedD/35.93s; exact hosted Framework3.12 remains unavailable. Logs `/tmp/task108-owned-model-{final-default.txt,final-coverage.json,py312.txt}`. Global Ruff/403format/Native requirements map pass. R1 affected assessments find no concrete remaining source flag in db5/0a+412/9e; these are not a new hosted or formal108 result.

Direct live source/TEST/docs/workflow/config bytes and Git trees equal9e; product/docs/workflow/config equal c5. Unchanged wheel SHAdaaf70f6d57e4617a9f920c1a8be9399b21a922433b2ef001b5ec93a877572ba and115 package source/resource entries match live again. Prior fresh wheel/sdist29 EACH under3.12/3.13 and133 sdist source/provenance checks remain adequate unchanged package scope; no rebuild solely TEST. Shared developer note8f2d captures only the scoped owned-child necessity, not the unretained hosted images/cause.

All actual latest hosted failure facts remain open at their scopes (terminal5207624/7P). No extra App Native, CI push/watch, owner-profile change, status/guard waiver or raw private export occurred. Known owned tests/Native/build/watch handles are inactive; named old failure archives remain preserved. Worker returns to original R1 for changed-source readiness only; manager owns subsequent integration disposition and every final qualification/delivery gate.


## Actual unmanaged AG status publisher and known SQLite READ race

CI520811 is terminal5/7P: all portable/lint pass; Linux Native only AG nested checkpoint fails6/history_conflict, common2/read4; Mac Native has the separate Claude/Pi/MCP findings recorded in task/R1. Old code3/reason0 rules out only one exact static identity message. No raw hosted thrown message/timing is retained.

Publisher trace of the actual initial checkpoint fixture excludes a managed periodic parent: Actor managed=False, no timers/watchers yet, configured bulk Stop removed and fixture hooks read-only. StatusLine registration.main runtime._observe→register(select=False) can change advisory activity while Native SQLite and explicit CLI sync operate. The proposed periodic final-pin counterexample is not used to explain this run or expand scope.

Existing controlled Native process/SDK fixture→actual status producer→actual owning SQLite backup/decode→actual main sync supplies the deterministic control. Seed common2, append actual SQLite steps to4 preserving prefix, invoke working→idle callback after source read. Descriptor delta is only agent_state; exact SID/endpoint/model/profile/cwd/path/source bytes/read count fixed. Stable controlP and old desired0 RED with exact registration-changed HistoryConflict (`/tmp/task108-ag-status-overlap-red.txt`), matching a possible actual fixture mechanism without claiming its hosted schedule.

The minimum product change introduces only a pure owning comparison on the existing adapter object, absent operation defaults exact. Shared history relation fastpaths existing same_registration; on mismatch selects only that same adapter. AGread_context validates both states with existing STATES, masks ONLY agent_state for registration_identity comparison. _sync_guard may use it only for request.harness=None (execute cannot materialize/write Native); managed checkpoint_running READ guard reuses it. Global action/register/SEND equality is untouched. No policy registry/capability/new query/retry/long Native I/O lock.

Actual public sync and managed outerguard controls reach4events once and repeat unchanged. Invalid/missing states, SID/endpoint/model/logical/context/unknown fields, destination-harness request and managed PID/birth changes preserve original common2/no Native writer. All Native SQLite bytes remain exact after each control's own declared append; pure comparison leaves inputs untouched/default other adapters exact.185 affected callback/periodic/public-sync/synchronization/codec/foreground checks pass (`/tmp/task108-ag-read-affected.txt`), Ruff pass. Source/SDK process observations are the existing controlled boundary, not actual client/kernel acceptance. Initial managed-repeat cache-miss expectation was corrected to one owning read per invocation after its changed status DTO; no product cache behavior altered. Product c5 wheel is now old, so fresh build/distributions/parity and affected R1/coherent review precede the conditioned one Linux checkpoint case; no new execution occurred.
