# Second R6 audit: ordinary protocol I/O budgets

Source `bab54442` (initial checkpoint `762cf5bb`) corrects the category missed by the first R6 audit and its
source review. Owner/manager explicitly directed all comparable ordinary fixture
short budgets to be controlled, not merely the two failed parameter instances.
No runtime/API/default/dependency/workflow change. Twenty-five test/helper files;
all111 runtime files remain unchanged. This is a work record, not self-acceptance.

## Concrete failure and limits of causality

Exact final-head CI47517275037/fc256c34 Mac/Python3.11 completed its portable job
with2failed/4823passed/18deselected in368.60s. Failures:
`test_opencode_api.py::test_unverified_admission_is_uncertain_and_never_retried`
(duplicate-data JSON), and `test_acknowledgement_fields_cannot_claim_acceptance`
(delivery). UNCERTAIN passed; POSTcount was0 where the response-branch test
required1. Reviewer original rawjob145665547346 is79148bytes/SHA256
3434ab1ceda638c5984683151975d1d7382ca83413a930d4911bc5f5ef7ee330 under
`/tmp/task016-fc256-completed-mac311/`. Both developer read attempts failed before
any saved bytes; local reviewer original is reused in the prepared final packet
collector, with no further fetch of that completed log.

The actual caught API error/path and runner scheduling are NOT retained by that
CI failure. A controlled source reproduction advances module-local time from0
to2 after the first actual GET with queue budget1: next `_session` fails with
`OpenCode API time budget expired`, UNCERTAIN/POST0. This demonstrates how the
ordinary real1s test budget can mask the intended POST response branch. It does
not prove the historical runner's physical cause. Earlier ae983 PASS is preserved
and does not make this failed exact final-head CI acceptable. Owner later canceled the already failed run. API readback: overallCANCELLED,
11SUCCESS/Mac311FAIL/LinuxNativeCANCELLED. Manager explicitly attributes cancellation
to the owner, not infrastructure/product failure. No Linux physical cause or
completion proof is inferred. Reviewer is the sole completed-packet collector;
developer will reuse its finalized original cache locally.

## Corrected comparable categories

| Existing fixture/category | Correction and retained checks |
| --- | --- |
| OpenCode HTTP API, including importing missing-history cases | Scoped FakeClock; original logical remaining check is kept, physical socket/Timer waits useNone. Real origin/PID/session/GET/POST/receipt/no-retry assertions unchanged. Shared helper covers all ordinary cases, not only failing nodes. |
| HTTP total header deadline and404 body drip | Controlled expiry at actual socket/header/body I/O; exact owned socket shutdown/cancel/join and non-absence outcome retained. No sleep-based race or pre-POST expiry. |
| Codex RPC | Remove listener/accepted socket2s caps. Scoped logical clock and original budget check before unbounded socket waits. Handshake/queue timeout cases advance only in the observed request handler; no0.2s wall sleep. Actual kernel peer and exact one queue request remain. |
| Pi RPC | Remove listener1s cap, logical Budget remains controlled, actual socket waits unbounded. Negative no-connect controls use immediate nonblocking accept, not0.02s windows. Total-deadline case advances at actual received request; no0.15s sleep. |
| OpenCode witness | Scoped clock and module-local socket proxy remove ordinary1s success limits. PID/UID/birth/enrollment/challenge checks stay real. Existing explicit dead-view deadline test may override that same scoped clock at observed busy I/O. Listener0.05s remains a stop-poll interval, not an operation expiry. |
| Owned OpenCode pipe | Scoped logical clock and real selector waits without expiry. Explicit deadline case sets clock to the actual absolute deadline; frame size/EOF/type/socketpair checks unchanged. |
| Claude MCP pipe output/input | Scoped clock, real blocking lock/selector waits. Negative full-pipe/held-lock/startup/partial-frame cases use actual nonblocking readiness and controlled clock advancement. Poison/serialization/partial-write/EOF assertions remain. Owned HTTP timer is fired explicitly against its actual socket. |
| Antigravity ordinary Python/HTTP | Scoped logical clocks; real selector/child waits have no fixture expiry. Unary header/body timeout callbacks fire only after actual partial I/O; body case awaits parsed headers. Real framing/content-type/truncation/one-request/diagnostic assertions preserved. |
| Pipe-holding descendant and config helper | Actual stdout receipt and leader exit precede controlled expiry; descendant has no implicit5s lifetime. Config query clock advances at its query boundary. Ordinary TERM death waits await exit; deliberately forced-stop/error escalation keeps its finite product grace. |
| Metadata/known-PID FD queries | Existing actual OS identity/format/hash/FD checks use scoped frozen logical time. Invalid/expired budget controls remain explicit. Standard-library/global clocks are not changed. |
| OpenCode writer | Shared ordinary writer clock controlled; import-deadline branch advances at its observed import callback. Exact one import/ambiguity assertions retained; no0.03s sleep. |
| Offline provider | Ordinary HTTP waits have no default cap; timeout Step waits for release, not2s auto-response. Client's deliberate0.05s read timeout is armed only AFTER actual timeout-handler entry. Handler/listener cleanup is still observed and joined. |
| Pi reload | Real pipe barrier replaces0.2s input-absence window. Parent checks completion predicate false at endpoint-only stage, child checks no premature stdin immediately before actual completion marker, then normal quit. |
| Network isolation positive control | Loopback control connect has no1s fixture cap. Negative denied-network probes keep their bounded fault check; timeout is explicitly NOT accepted as successful denial. |

## Positional/helper follow-up

The first full762 macOS check exposed another concrete same-category failure:
`test_tmux.py::test_real_subprocess_wrapper_passes_stdin_and_arguments_without_shell`
raised subprocess.TimeoutExpired at actual1.007s for its positional1s Python
stand-in argument. The wrapper test now usesNone for its private subprocess wait,
without changing runtime implementation or the public operation deadline.
The initial textual inventory did not discover this positional argument.

The AST positional-candidate supplement prompted additional controls: OpenCode
cold fake CLI child waits have no fixture cap and metadata logical time is
scoped; actual error-group cleanup clocks remain real. Owned Codex bootstrap
positive clocks are frozen; expiry/retry progress advances in observed mock RPC
callbacks. Related owned runtime/handoff, Pi managed/registration and Claude
observation clocks are controlled. Pi helper pipe expiry follows an actual frame
and no-EOF readiness. Handoff's100x2ms cap is removed; it awaits kernel flock
release. Other range loops generate finite data or project bounded caught
tracebacks; they do not poll for completion.

Early original reviewer feedback was applied: held-lock refusal requires the
positive exact0.01 acquire argument, so omitting the bounded interface is caught.
Unary tests require exactly one Timer and actual peer EOF after its explicit
callback, then cancel/join. No normal I/O expiry is added.

## Inventory classification and retained semantics

[Exact-source direct-pattern inventory](r6-protocol-patterns.json) supplements the
original immutable timing-inventory.json. Also searched Budget constructors,
public request/client factory numeric inputs, connection/selector/lock/process
waits, and elapsed-time assertions; this regex listing alone is not proof of
completeness. The category assessment distinguishes these remaining uses:

- Specified product CLI/runtime deadlines and public argument/assertion values
  stay unchanged, including Native15s CLI operations. Core writer lock budgets
  remain product contention behavior, not fixture completion watchdogs.
- Ordinary protocol input values1/2/etc remain valid logical API inputs with
  controlled time and unbounded actual fixture I/O. No constants were increased.
- Explicit negative timeout/cleanup tests retain the timeout under test only at
  an actual owned-process/handler/readiness boundary, or advance controlled time.
  Fake-only exception/argument forwarding tests have no real timed wait.
- TERM/KILL graces occur in actual error cleanup/escalation. Normal success and
  expected-negative-result death observations await known death without expiry.
- Poll/yield sleeps (including listener stop polling), deliberate fault latency
  and negative deferred-admission observation windows are not positive completion
  limits. A delayed echo actor is intentional input fault placement, not a test
  success SLA; the parent still awaits the actual echo.
- Optional finite diagnostic reads retain incomplete/unknown fields; timestamp
  identity/cadence checks and captured elapsed diagnostics are not latency SLAs.
  Inert AST test deadline fields and constructed timeout exceptions do not start
  a functional timer. No real elapsed-duration success assertion was added.

## Verification checkpoint and preserved failures

Earlier focused checkpoints:226PASS2.09s (OC/Codex/Pi),542PASS9.47s (broader14
files before latest barrier/staging improvements),67PASS2.05s (finalized leader/
config staging),92PASS1.33s (provider and metadata after header repair). Current
Ruff337/map checks PASS. Full EXACT762 results were Mac4824PASS1FAIL/125.43s
(branch above85) and Linux4805PASS14FAIL/184.98s: all14 Linux failures asserted
missing existing requiredGit, before config behavior. These are failed checks.
Initial Linux chown setup failed before tests because capdropALL denied ownership
changes; UID1000 tar extraction repaired setup. Original ordinary container was
removed/absenceverified; installed111runtime files equal. A derived ordinary
image adds only existing requiredGit (CI already supplies it), network only setup;
no repo infra/dependencies/Native clients added. Final exactbab checks are
running/preparing and will be recorded separately; none of these partial checkpoints claims a final
full-suite or Native pass. Source-derived total stays4825Mac/4819Linux and
12Nativeeach; no test cases were added or removed by this fixture correction.

Development failures remain qualified: initial2F224P missing HTTPException in
local proxy and unchanged body-drip timing; corrected both. An accidental
root-relative patch from works failed BEFORE edit, then redundantly repeated
that same failing check; not passing evidence. Unary proxy first omitted
IncompleteRead:3F95P, fixed by preserving the original module namespace.
Provider entry-barrier test initially omitted Content-Type, causing request
rejection before handler and a blocked event wait; developer interrupted only
its own pytest PID after129PASS53.69s, repaired the header and obtained92PASS.
No wall timeout was added to make this preparation error look successful.

No new CI/native experiment/paid inference/source push/tag/publication or account
change by developer. Task remainsWORK. Original independent review is required
before any manager-selected new CI. Existing fc256 run continues separately;
its failure is not overwritten or silently retried. Root LICENSE/owner edits and
all earlier failed/successful packets remain preserved.

Follow-up bootstrap check initially1FAIL272PASS: frozen time removed incidental
real elapsed-time decrease. Its explicit retry callback now advances controlled
time; subsequent related241PASS2.80s preserves the decreasing-total-budget oracle.
The first AST supplement attempt used old systemPython and failed parsing match
syntax BEFORE any edit; rerun with locked projectPython. No passing result inferred.

## Final correction verification progress

Exactbab54442 macOS fullPASS:4825tests/0fail/error/skip/18deselected/61warnings,
129.69s, branch85.66763425253991%, combined90.95264234742253%. Original reporter
[Mac report](bab-macos-portable.json) retains commitlocal; this wrapper binds it
to exact local source, not hosted CI. Failed762 reports are retained separately:
[Mac](762-macos-portable.json), [Linux](762-linux-portable.json).

Git-only ordinary image completed setup (410.1s apt download/install+imageexport),
based on same35d image with matching rootfs prefix plus one ordinaryGit layer.
New exactbab Linux check is running networknone/init/capdropALL/UID1000/umask022/
2CPU/2GiB/pids256, tar extraction asUID1000 (no chown cap), locked --no-sync.
Network was used only for ordinary test-tool setup; no repo infra/deps/Native.
Image identity in /tmp/task016-r6-git-image.json. No LinuxPASS claimed yet.

## Final exactbab full result

Both full checks now PASS for bab54442: Mac4825/0FES/18d/129.69s, Linux4819/0FES/
24d/191.88s. Branch85.66763425253991%/85.70391872278665%; combined90.9526423474%/
90.9626228854%. [Linux original report](bab-linux-portable.json) retains local
reporter field; verification.json correction_bab54442 binds both reports/XML/
coverage/log hashes to exactsource. Ruff337/requirement/staticNative maps PASS.
Installed runtime111 byteequal; Git2.39.5/UV0.13/Python3.12.12, no Nativepaths.
Containergh-task016-r6-category-final removed; successful filteredlisting verified
absence. Originalcontainer also removed. DerivedGitimage74cf retainedlocalcache,
35base unchanged. No active tests/Native/watcher owned bydeveloper.

Original source review pending; fulllocal passes do not approve source or replace
required hosted Native/CI. Cancelledfc256packet ada48857 preserves12ZIP/13actualraw/
20originalJSON and requiredgatesFALSE;0575 originalreview rejects it. No claim
that this unit-fixture correction proves the canceledLinux Native physicalcause.

## Original independent corrected source acceptance bab54442

Reviewer/1 accepts exactbab54442aea0f60866442fe77bba19084e1037f9 in this coherent
source/focused scope. The reopened ordinary API timing category and earlier
held-lock deadline-interface finding are closed. No wholeTASK016, hostedNative,
release or publication-result acceptance is implied. Prior0575/cancelledfc256 and
all failed preparation/full checkpoints remain unchanged.

Independent exactdiff:25test/helperpaths ONLY versus reviewed523/fc256; all111
runtime source/resources, public interfaces/defaults, workflows, metadata/version
and dependencies unchanged. No runtime API timeout was enlarged or removed.
Existing FakeClock and local boundary shims replace ordinary fixture wall limits;
original logical remaining checks still execute before actual untimed I/O.
Functional request/response/ownership/PID/UID/SID/cwd/admission/receipt/history/
exact-onePOST/no-retry/input/normalexit assertions are retained. Deadline subjects
advance controlled time at actual RPC, pipe, lock, process-output/header/body or
configuration callbacks, with real owned descriptors and required outcomes.

Specific original-review controls independently read and exercised: sharedOpenCode
server covers the whole malformed/refusal/import/missing-history category; real
header socketpair callback shuts only owned socket/cancels+joins; body404 deadline
advances inside actual response writes; Codex handshake/queue and Pi exchange
advance at received requests; heldwirelock requires blocking and exactpositive.01
timeout before forced acquisition failure. Thus dropping the product's bounded
acquire argument cannot silently pass that test. UnaryHTTP asserts one stopped
timer and actual peerEOF. Reload completion uses a real release pipe, observes
endpoint predicateFALSE before release, then verifies normalquit; provider timeout
starts only after held-handler entry. Owned descendant, config and bootstrap
stages use explicit observed output/exit/callbacks. Synthetic metadata/FD clocks
and actual flock state replace incidental elapsed time/poll counts.

No optional generic timing framework, new dependency, real Native client or
Native state was introduced. Remaining short public values are logical test
inputs, deliberate subject deadlines/actual forced cleanup, polling or bounded
optional diagnostics as classified above. Specified product15s/runtime ownership/
admission/history/cleanup semantics remain. Inventory is a discovery aid and
source-bound record, not automated completeness or physical-cause proof.

Own exactgitarchive snapshot pointer/tmp/task016-review-r6-protocol-location.
Independent affected23unit-file selection from works/, existing external locked
environment /tmp/task016-review-functional-venv:
`uv run --locked --no-sync pytest --no-cov -q` plus all23changedunitpaths.
macOS967PASS23.37s; isolatedLinux965PASS/2Darwin-onlydeselected21.29s/0skip.
Linux ordinaryGitimage74cf7588, readonly exactsnapshot/networknone/init/capdropALL/
UID1000/umask022/2CPU/2GiB/pids256/tests-rootPYTHONPATH/uvlockednosync; --rm and
absence verified. Ordinary Python/loopback/PTY/kernel/file actors only.
Ruff/check+format337, requirement mapcomplete and staticNative selection mapPASS.
Own installed runtime111 bytes equal exactsnapshot. No redundant full-suite
replay, source build, Native provision/execution or paid inference by reviewer.

Independently matched developer originalfull XML/coverage/log/report SHA256 for
BOTHplatforms to verification.json correction_bab54442:4825Mac/4819Linux/0FES,
branch85.66763425253991%/85.70391872278665%. Reportercommit=local stays qualified;
wrapper binds exactbab source, not hostedCI. Linux ordinaryGit setup/cache and
prior missing-tool failures are environment evidence, not new product dependency
or Native proof. Earlier762Macfailed1s tmux wrapper and14LinuxmissingGit failures
remain retained. Controlled pre-POST reproduction explains a possible mechanism
without proving the historical fc256 caughtAPIerror or canceledLinux cause.

No source blocker remains to manager selecting ONEcoherent newhead normalCI.
Required all13/effective latest exactcommit gates, bothOSNative12each and final
release/build/publication checks remain. Owner standardTrustedPublishing1.0.0
authorization remains effective; failed/cancelledoldhead cannot be substituted
or relabeled. TASK016WORK pending those gates. Reviewer did not push/dispatch/
retry/cancel/executeNative/tagpublish/changeaccounts or editproductcode.
OwnerLICENSEfac6b5d1 and peer changes preserved.
