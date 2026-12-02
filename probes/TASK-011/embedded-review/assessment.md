# TASK-011 embedded evidence assessment

Reviewer: reviewer/1. Evidence:249c4f3; exact fixture a2d2bca,
preflight98af9ef, capsule2115a081, product3416951, image51.

The qualified two-observation result is supported. No correction or native replay
is required for this scope. TASK-011 stays in work; this is no implementation,
capability, default-mode or lifecycle/delivery acceptance.

Run from the repository root:
`python3 probes/TASK-011/embedded-review/check-evidence.py`.
Independent read-only verification passes:12 artifact hashes, three controller
copies, four raw hook records, two distinct native processes, ten Internet-family
trace records restricted to127.0.0.1, terminal reply markers and cleanup records.
No native client was launched during assessment.

Raw hooks agree with the controller: new PID44/birth27928253, resumed PID115/
birth27928505, exact native executable/hash as immediate parent of both callbacks
in each view, one SID and transcript path, startup/resume Start and other End.
Each pair retains exactly its own two allowlisted environment values. Callback
monotonic order and boot ID agree. Both native exits are0, with no managed daemon,
control socket, forced cleanup or remaining native process reported. The driver
records pinned image51, no mounts, network none, successful exit and container
removal. IPv4/IPv6/DNS denial and positive child audit pass. Optional announcements
CONNECT requests were rejected without tunnels; local provider requests total4
with no rejection. These are fixture observations, not Core ownership proofs.

Prefix preservation and resumed provider context are qualified oracle evidence:
raw rollout and provider bodies are absent. The exact previously inspected frozen
controller asserts old byte-prefix equality, one rollout, native version/source
and same SID; the capsule checks actual provider context. Exported hashes and
booleans agree with those assertions, but cannot substitute for independent
inspection of missing raw bodies. Findings disclose that limit correctly.

The proposed fresh-TUI integration remains a candidate for manager assessment.
These observations support process identity and per-launch hook environment for
fresh native processes. They do not establish same-TUI reentry, delayed old-hook
handling, safe current-session probing, verified tmux delivery, exclusive writer
or macOS support. Preserve the approved narrow same-process policy and evaluate
its concrete implementation when provided; no universal generation mechanism or
all-client census is required by this assessment. Embedded queue is explicitly
unsupported by the inspected pinned source. Default/mode changes need their
approved requirement basis before implementation. The prior falsified inode
proof remains rejected. No product code or requirements were changed.

## Minimal integration proposal — source-only assessment

Reviewed the current minimal-integration-proposal.md against FEATURE002 R3/R5,
FEATURE003 R1-R3, FEATURE006 R3 and FEATURE007 R1-R3, plus the optional approved
CHANGE004 contract. The proposal correctly keeps defaults unchanged and rejects
PID+SID as a sufficient immutable callback identity. Its fresh-process selection
transport and reuse of existing Core services are reasonable candidates; they
are not yet verified integrated behavior.

Concrete pinned-source basis (codex-source/0.165.0/codex-rs/ below TASK011):

- tui/src/app/session_lifecycle.rs:550-704 independently changes active_thread_id,
  keeps multiple thread channels, handles replay-only selection, and restores
  snapshot.input_state. Selection and per-thread backend liveness are distinct.
- core/src/session/session.rs:2004-2032 queues the startup source; it does not
  publish a foreground-view lease to the external helper. Hook schemas and the
  observed records contain SID but no paired immutable activation identity.
- tui/src/app_server_connection.rs:18-20 rejects Embedded remote connections;
  tui/src/session_queue_commands.rs:32-35 rejects no-daemon queue without an
  explicit remote endpoint. A separate server would not become this embedded TUI.
- The inspected app-server protocol and installed readonly client return backend
  thread/status/direct-input metadata. No reviewed field binds those answers to
  a particular TUI's active_thread_id or its editable input/approval state.
  thread_attachment.rs describes persisted thread attachments, not TUI focus.

The A-B-A example is a concrete design counterexample to a proposed PID+SID-only
receipt, not a reproduced native race: the source permits view changes while the
PID survives, and the proposed receipt would compare equal after return to A.
A delayed callback must retain its original owner, never recover it from today's
descriptor. If integration cannot distinguish reentry, conservative unknown and
refusal suffice; this does not require implementing CHANGE004, an all-client
census, or a universal generation mechanism for Codex. Rejecting B init alone
cannot attest what a terminal currently submits to during the intervening view.

Clarification to the proposal's general probe language: exact foreground SID and
prompt/input attestation are necessary for this proposed terminal route. They
are not an additional universal condition on a future independently verified
backend-directed native queue. Such a managed route could address its exact
registered backend without terminal focus, provided native owner/admission and
receipt requirements are established. Current managed metadata evidence alone
still does not establish that binding. View loss also does not prove writer death.

No existing reviewed interface closes the embedded active-SID/prompt gap or the
managed TUI-to-owner binding gap. This is a bounded assessment of the inspected
pinned interfaces, not proof that no native interface exists anywhere. Mode
selection alone closes neither gap. A source-backed concrete association can be
reviewed next without a new framework or native campaign; otherwise preserve
unsupported/unknown for the affected paths. Ordinary configuration merge and
native history work remain separable existing-scope candidates for the manager.
No owner mode decision is needed merely to record this result. No product edits,
native execution, new approval request or TASK011 acceptance occurred.

## Active-input source candidate, preliminary review

The16 active-input-source-manifest.json SHA256 and Git blob hashes independently
match the retained source bytes. Source status_surfaces.rs:816 exposes the full
ChatWidget.thread_id in statusline;963-965 truncates the terminal-title version
to32 characters;1013 onward derives Ready from run-state buckets, separately from
composer emptiness (bottom_pane/chat_composer.rs:1161). The feasibility document
correctly distinguishes these surfaces. Full visible footer ID is a plausible
bounded observation target, not a complete safe-terminal probe. Hidden/truncated
ID is unknown; Ready with an unsubmitted draft must not pass an empty-input check.

Manager scope is ONE private native observation after exact fixture preflight
and isolated tmux availability metadata: full SID/native-process match, adequate
and narrow widths, a known unsent Unicode draft without Enter, no provider-call
increase for draft/edit operations, and normal owned cleanup. No frozen controller
or tmux availability metadata is submitted at this review checkpoint; execution
preflight therefore remains pending. This is not a rejection of the source
candidate or authorization to install dependencies/change images or use host
tmux. Source findings do not authorize product display-setting changes, message
submission, capability claims or a broader prompt campaign. No native run occurred.

### Isolated tmux prerequisite result

Metadata script hash matches driver ae59a39b; inspected script only searches
/usr/local/bin:/usr/bin:/bin and lists /tmp/tmux-* without executing a client.
Raw report finds no tmux in that path and no matching entries. Image51 driver
records exit0/network-none/no mounts/container removal. This supports the stated
bounded absence, not an exhaustive filesystem search. Exact native preflight
remains pending. No host tmux fallback or infrastructure addition is authorized
by this review; the manager can coordinate the minimum test-only option already
recorded in footer-tmux-metadata-findings.md. No replay is needed for metadata.

## Exact ONE footer fixture preflight

Frozen capsule d0b5f0d6f93c5363a0b188b236ff743c7fd3eb90088ef73381e123c2aecfab40,
controller f6ab0f00c2398f26b6edc8fb4bbf785910c501c8cb1e0a2a87ff30da2a4cbed3,
recorder0a6e2fc9, exact341 archiveb6d718 and63 wheel6e4 runtime files independently
verified, including embedded controller/recorder text. A reviewer checker initially
assumed AST traversal order for encoded blobs and selected ZIP as gzip; identifying
blobs by format corrected that checker, and all comparisons pass. No fixture was
modified. Independent actual localhost HTTP stream/nonstream Responses counter
smoke passes1/2 at this exact capsule hash; no native client executed.

Infrastructure records1655b1b support the manager-approved51 ->438 ->885 image
chain: three new Debian arm64 packages only, explicit versions/deb hashes/official
APT metadata and signed repository configuration, native/Node/manifest/ps hashes
unchanged. Strict fake-only bootstrap records foundation60a77, mandatory three
network denials, positive child trace, tmux39d32aa9, fake0/private server pidfd exit,
network-none/no mounts/container removal. Historical provisioning/bootstrap
failures remain preserved. Package bytes remain in the recorded image; this
assessment compares retained provisioning reports, not newly downloaded packages.

The whole controller path was inspected: one direct ordinary native TUI argv on
an explicit private tmux socket/config; pane PID birth/executable/hash wait;
normal actual-prompt consent; official rollout metadata and raw Start SID/cwd/
path/daemon-parent hash; fixed reply/full footer before baseline; literal Unicode
draft without Enter, known-count Backspaces, wide/narrow/restored snapshots;
provider count unchanged; normal /quit and pane dead0; native daemon stop and
verified private native-process cleanup; owned tmux server pidfd exit. Generator
retains exact native/Node/lock/foundation hashes, rejects external proxy tunnels,
requires final provider count equality, successful TUI/daemon exits and cleanup.
Driver retains55s audited invocation/120s outer, explicit885/network-none/no mounts
and unconditional container removal. No queue/resume/second TUI or Core mutation.

No confirmed blocker to the previously manager-authorized at most ONE observation
with this exact capsule and explicit final885 image. This preflight does not
predict native rendering success: unavailable/truncated footer, draft deletion or
shutdown failure must remain failures, not authorize a second launch or weaker
oracle. Bottom8-row exact SID+Ready predicate is explicitly an observation only;
absence of the full known draft after Backspaces is not a general empty-composer
proof. Plain/styled snapshots are separate reads and must not be represented as
one atomic state or full raw terminal stream. Managed hook parent is the daemon,
not pane authority. No ready-input, delivery, callback binding, default or product
capability acceptance. Native resource clear; reviewer launched no native/tmux.

## First footer observation failure assessment

Exact d0b5f0d6/885 run is a preserved failure. Independently checked all13 exported
artifact hashes, report/controller/stdout equality, raw hook equality, explicit
image/capsule/driver, five Internet-family trace records all127.0.0.1, isolation
and positive child audit. Raw Start/End SID agree; daemon99/birth/hash has pane
TUI48 as ancestor. Final frame contains full SID+Ready at zero-based23/40 with16
trailing blank rows. Source original footer() examines only last8 physical rows.
Reviewer preflight missed this inline-screen geometry; it was a fixture predicate
fault, not demonstrated absence of the native footer.

Independent actual saved-frame replay reproduces original None and the proposed
trailing-blank normalization match; a different full SID remains refused. This
is no native replay. Trimming blank pane padding is a narrowly justified geometry
correction for the observation predicate, not a complete composer parser or a
safe-input claim. Exact changed bytes still require preflight. No wider match,
ID prefix, timeout increase or extra scenario is justified by this fault.

Only final snapshots exist. Independently confirmed wide-empty/draft/cleared,
narrow/restored and rollout-metadata artifacts are absent. No draft typing,
provider baseline/delta, resize or normal /quit occurred. Native process cleanup
was forced; official daemon stop0, exact recorded native cleanup, tmux server
pidfd exit and container removal are reported. No normal shutdown pass. The
secondary cleanup assertion compares raw hooks with missing report.session_id:
source assigns it only after failed readiness returns. Raw hooks agree, so this
is a diagnostic fault, not evidence that cleanup passed all checks or that SID
identity was independently exported earlier. A corrected fixture should validate
raw Start/End equality independently when the main operation fails, preserving
all forced-cleanup failure semantics and exact-SID requirements on success.

Manager now conditionally authorizes ONE corrected same-objective observation
after exact preflight. Current failure assessment does not satisfy that preflight
or authorize execution of unknown changed bytes. Preserve original evidence;
no automatic retry. Task/default/product/authority/capabilities stay unchanged.

## Corrected footer fixture exact preflight

Capsule79f6be6090868d7accd216c6521330ef075732c260e7fecd1d7a87481859b80e,
controllera82f6dd34ff513c82b72d176b4c078e462eda61a84a5b4916de3bba6cfcd248e
independently checked against retained d0b5/f6ab originals. Controller differs only
in trailing-blank normalization and independent Start/End SID comparison plus
main-SID comparison when assigned. Capsule AST differs only in that controller
text and regenerated gzip representation; decompressed archive is byte-identical
to exact341 Git archiveb6d718. Wheel6e4 and all63 runtime source files still match.
Generator otherwise unchanged. Initial comparison rejected the changed gzip
encoding; comparison of decoded archive bytes resolves that checker discrepancy.

Independent offline exact-statement replay passes actual saved native frame,
wrong full SID refusal, missing/matching main SID diagnostics, and refusal for
wrong main SID or different End SID. Independent actual localhost HTTP counter
stream/nonstream passes1/2 at exact79f6 capsule hash. No native client or tmux run.

No confirmed blocker to manager's conditional ONE corrected same-objective run
using this exact capsule and explicit885 image, original55/120 bounds and pins.
Previous whole-path preflight applies unchanged; no timeout/scenario expansion.
Original failure remains failed. Failure-diagnostic acceptance without a main SID
does not turn readiness failure or forced cleanup into success. Footer predicate
remains an observation, not input safety or native owner authority. Execution
failure cannot authorize another retry; TASK011/default/capabilities unchanged.

## Corrected footer observation evidence assessment

Exact588cc1b/79f6be60/a82f6dd3/885 completes the bounded objective. Independent
saved-data assessment passes24 artifact hashes, report/controller/stdout copies,
raw hook copies and official rollout metadata0.165 SID. Actual frozen footer
function matches each wide frame, refuses a different full SID and returns None
for narrow28. Known Unicode draft appears only in its intended frame while full
SID+Ready persists; cursor moves2 ->23 ->2. Command sequence contains no Enter
from draft typing until /quit and uses exactly19 Backspaces. Restored wide frame
again has full footer and no known draft. Provider baseline/final count2 agrees
across records, with no rejection and reported delta0.

TUI48 is the pinned executable; hooks are directly parented by pinned daemon100,
with Start ancestry to TUI48. Both events carry the same exact SID. TUI exit0,
daemon stop0, no forced TUI, only updater140 recorded for owned native cleanup,
private tmux server pidfd exit, driver0/network-none/no mounts/container removal
agree. Seven Internet-family trace records are all127.0.0.1; mandatory denials
and positive child audit pass. Original failed observation remains unchanged.

No correction or native replay is required for this qualified observation. It
proves displayed full-SID, controlled unsent-draft/width behavior and normal
shutdown for this one ordinary managed TUI. Ready with a nonempty draft is an
actual negative control against Ready-only admission. This does not implement or
verify a general empty-composer/attachment/modal parser, post-paste admission,
Core selection/managed reuse association, A-B-A callback identity, receipt,
writer inactivity or safe terminal delivery. Separate frame/metadata reads are
not atomic attestations. TASK011 remains in work, capabilities/defaults unchanged;
no reviewer native/tmux execution, resource clear.

## Concrete conservative process-scoped integration assessment

Manager requests a useful implementation path without assuming optional004 or a
universal epoch. A legacy TUI-process owner is a viable conservative candidate;
current source session.py:644-667 already preserves an exact process/runtime/SID
registration and refuses another live runtime. It need not implement same-process
activation replacement to make useful progress. Treat the selected TUI process
as the registered runtime; do not issue a new label for a different live SID or
claim a fresh activation merely because focus returns to A. Optional004 would be
needed only to claim its distinct activation replacement policy and semantics.

Concrete bounded path for the existing private parser checkpoint and subsequent
manager-coordinated integration:

1. Use actual native TUI PID/birth/executable provenance, fixed target and existing
   Core launch-child checks where supplied. Fresh empty target needs no predecessor.
   Existing exact child selection transport is permitted; text alone is not owner
   proof. Current controlled managed Start ancestry is usable evidence for this
   sample, but reused-daemon hooks must remain unknown unless association is proved.
2. Preserve one exact legacy registered owner; capture native origin separately.
   A different displayed SID makes the terminal route unknown/deferred. A return
   to the original SID is not permission to manufacture a replacement label or
   infer an unobserved activation. Fresh-process resume must get its proper new
   process identity/label under existing guards. No descriptor-only receipt.
3. Private expected_input parsing can consume the source and saved real frames,
   reject unsupported geometry/state and compare the entire supported composer
   representation. Keep safe_terminal false until the actual supported probe and
   shared pre/post-paste path are verified. Known-draft substring absence, cursor
   position or Ready alone remain insufficient. This is already delegated private
   implementation work, not another request for an open-ended probe campaign.
4. An End without its own immutable original owner must refuse automatic mutation.
   Reading the current descriptor at End entry does not create that receipt.
   Preserve the sync-then-stop control flow: sync failure cannot skip the stop
   attempt, and an unpaired cleanup attempt must refuse rather than call the
   unguarded explicit-user stop path. Explicit user stop/gc remains available under
   its existing contract; Core run final sync and history exclusions remain intact.

This is a safe partial-support route under the current unsupported/uncertain
contracts, not a waiver of lifecycle acceptance. If ordinary End cannot acquire
its original tuple, document automatic finalization as unsupported for that case;
manual stop/gc does not establish that automatic lifecycle requirement passed.
It does avoid unsafe cleanup while implementation proceeds, without a new owner
API, registry, broker or universal generation requirement. Repeated init and old
callback tests must evaluate the concrete chosen process-runtime semantics, not
presume every displayed-view switch is a new registered activation. No first-
launch predecessor gate or broad client census is introduced.

No mode/default proposal is approved by this assessment. Existing managed mode
needs its actual TUI/selection association checked; explicit embedded observations
do not authorize silently changing run. Public safe-terminal, same-process
replacement and whole TASK011 acceptance remain gated by their exact supported
behavior. Next useful checkpoint is the authorized private conservative parser
and concrete process-owner integration source, with unsupported branches explicit.
No new native campaign, product edit by reviewer or owner request occurred.
