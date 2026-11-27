# TASK-012 initial investigation

Executor developer/1. Started after committed TASK-011 fault6d93c27 clean boundary;
manager authorized TASK-012 as sole implementation. All four dependencies are in
done/. TASK-011 stays incomplete, its unsafe writer witness is not reused.
Root LICENSE preserved; no product code changed or native Claude launched yet.

Read approved SPEC/TASK and FEATURE-003/005/006/008, TASK-001 report and common
contracts. Claude candidate remains2.1.209, Node22.19 unchanged. Existing full
npm lock SHA256f58322a78d5ef245c8c314de2efae22673b5df345f9f60cd9de308c3e6a740b6
contains Linux arm64 glibc and musl packages. Read-only npm metadata verification
matches exact versions, public artifact URLs and SHA512 SRI for top-level/arm64
packages (claude-pin-metadata.json). No client execution or support claim.

MIT session-migrate fefb719 sources/LICENSE match TASK-001 hashes exactly; selected
files are retained in upstream/ with upstream-manifest.json and reproducible
research-sources.py. Adapt native parser/writer inside Claude package with notices;
no proprietary Claude implementation is copied.

Official current docs (read through web tool):
- https://code.claude.com/docs/en/hooks documents root hook identity and lifecycle
  reasons, including interactive resume/clear. Current docs contain version-specific
  changes after2.1.209, so they do not prove pinned behavior. In particular current
  End timeout text notes behavior changed at2.1.268. Verify actual pinned callbacks
  and deadlines rather than assuming current semantics.
- https://code.claude.com/docs/en/channels documents authenticated, explicitly
  opted-in preview Channels. No real authentication, guessed socket or sender
  inference is authorized. Native send remains unsupported unless a permitted
  actual protocol is independently proved; tmux needs separate prompt safety.
- https://code.claude.com/docs/en/settings documents project/user configuration
  scopes; selective merge must preserve unrelated settings/hooks/order.

Direct urllib retrieval of four .md documentation URLs returned403 and is retained
in official-documents.json; no failed content digest is claimed. Web reads of the
canonical official HTML pages succeed. Source hash verification above is independent.

Local amd64 emulation has previously failed positive syscall capture; never run
native clients there without a passing fresh audit. Existing native ARM64 helper
supports only Codex by explicit prior approval. Request manager approval to add
Claude-only Linux arm64 executable selection from the already locked2.1.209 package,
keeping all pins/locks/Node/x64 gates unchanged, before provisioning or native run.
Continue independent native history/source/fixtures while approval is pending.

## Approved provisioning and first native smoke

Manager approved only Claude2.1.209 Linux ARM64 glibc selection; product test
infrastructure commitf4b4852 keeps all lock bytes, Node and other versions intact.
37 focused tests and951 portable tests pass, no skips/one native deselection,
actual branch87.763%; Ruff/format pass. Initial formatting check failure is
retained, corrected before tests; no adapter functionality was added.

provision-arm64.py overlays exactf4b4852 works/ archive on prior verified
prerequisite image91efc293, uses existing verified Node22.19 and npm ci
--ignore-scripts with unchanged full Claude lock. No native execution in setup.
Actual binary ELF64 little-endian machine183 (AArch64), SHA256
278cb68ef7217cfcc5c949d2573bb8e59a8b1305f76689fba88eb722b0d9e2f0;
lock SHA remainsf58322a7. Final local image81024fe09cf0; full digest/source/archive
and manifest in arm64-provision*.json. Setup network disconnected, no mounts,
container removed. Existing Codex in base image is not invoked by TASK-012.

arm64-preflight passes actual external IPv4/IPv6/DNS denial, captured synthetic
grandchild loopback and rejection of a deliberately external synthetic attempt;
zero native calls and container removed. Native probes repeat mandatory preflight
before every root client call; no emulated-audit fallback.

native-initial verifies actual version/help exit0, then print times out. Fixture
mistake: API key was credential-free-loopback, whereas strict mock accepts only
local-dummy; its code rejects this key before parsing/recording requests. Initial
provider diagnostics were not collected after invocation raised; do not claim an
observed saved401 response. Trace shows only local retries, failed report and
cleanup retained. native-initial2 corrects key and collects provider diagnostics
in finally: actual2.1.209 bare print exit0, one Messages request, fixed reply,
zero provider rejection, matching session UUID/cwd/version transcript. This is a
headless history-oracle smoke, NOT send, lifecycle hooks or TUI acceptance. Bare
skips hooks. Native transcript includes queue metadata plus UUID parent graph and
last-prompt leaf, confirming upstream shape. Strict socket audit passes; removed.

## Fresh interactive startup audit blocker

native-tui-observe attempts ordinary interactive startup (no bare/print, no
permission bypass) in a new private home. Actual version/help pass, but TUI sends
HEAD / to configured loopback gateway, then attempts external DNS and shows
Unable to connect to Anthropic services. Strict audit correctly fails; no provider
Messages request. This is not lifecycle evidence. Controller only observes then
interrupts; no onboarding/trust state is written or guessed.

native-tui-head adds a fixture-only HEAD / 200 health response for the observed
local gateway request, preserving exact existing POST auth/schema/fixed replies
and network audit. It records one local HEAD, but ordinary TUI still attempts
external DNS and exits with the same startup error. Thus a missing local HEAD
route is not sufficient explanation. Both failed probes/trace/UI are retained
and containers removed. Do not fake remote Anthropic responses, modify native
client code/auth/trust state, permit external egress or silently substitute bare
print for TUI/hook acceptance. Investigate officially supported offline/gateway
startup behavior and continue independent history work.

Official primary documentation narrows the startup blocker:
https://code.claude.com/docs/en/errors#unable-to-connect-to-anthropic-services
explains that initial setup probes Anthropic service endpoints before login. It
also identifies later gateway-policy exceptions: managed gateway configuration
began skipping this probe after2.1.247, and ordinary user gateway settings after
2.1.295. These are newer than candidate2.1.209, not proof of a supported path at
our pin. Current official env-vars reference has no documented general onboarding
or connectivity-skip switch. Do not inject completed-onboarding state, exploit an
unreadable policy file, spoof remote service responses, or assume gateway auth can
be bypassed. No candidate pin/configuration policy changed. Manager notified;
continue actual cold-resume history proof independently.

## Private Claude codec checkpoint

Private native history.py now implements strict2.1.209 UUID graph selection,
source/cwd/version validation, physical-prefix plus active-branch cursors, completed
linked tool pairs, ordered text/images, compatible plain compaction summaries,
scoped tool-ID normalization and content-free omissions. Unknown/replaced/rewound
branches, malformed/duplicate/nonfinite JSON, subagent roots, pending/orphan tools,
invalid media and unproved preserved-segment compaction fail closed. Pending tools
and descendants beyond a lagging saved leaf hold the physical cursor; future
records are not prematurely counted as lost. MIT provenance/notices retained.
Adapter.py remains untouched and capabilities empty; no product storage or hook
method has been advertised. This is NOT a completed adapter or final task review.

62 focused tests pass (history-focused4.log); final1013 portable tests, zero skips/
one native deselection, actual branch87.9050925926%; Ruff/format pass. Wheel/sdist
build and29 installed distribution checks pass. history-final2-* and distribution
logs retain exact results. Earlier focused2 had57 pass/two fixture errors: one
nonexistent helper import and invalid noncanonical tool roles in the test; both
corrected without weakening shared validation. Selected source fixture is
unchanged; no historical native fixture relabeling.

native-product-codec first completes native cold resume and loads all expected
repeated text, valid generated PNG and two distinct linked tool pairs, but fails
the incremental oracle. Native appended an assistant message explicitly marked
model=<synthetic> plus a metadata user prompt; the reader initially exported that
runtime assistant message. Exact raw evidence retained. Codec now omits only the
explicit native synthetic-model marker with a content-free counter; it does not
filter message text. Regression confirms an ordinary model reply containing
No response requested. is preserved. Lagging-leaf and NUL-path guards also tested.

native-product-codec2 overlays exact final codec SHA256
6f17c2541dcd78de0d490f1f5f50e08d4e00f0a269840d6fbb10b3c1e19ba249 on
recordedf4b4852 image source; actual pinned2.1.209 cold resume passes. Twelve
canonical events, repeated identical text, user/tool-result PNGs, two same-ID
source tool pairs normalized into distinct linked native pairs; one fixed local
turn, exact same native UUID/prefix retained, precisely two new portable messages.
Private publication here is fixture-only, not product storage/adapter acceptance.

native-product-compaction uses that exact module and compatible native summary
in original relative position. Thirteen canonical events and actual summary load
pass, repeated text/remaining linked tool/image context and two new messages
verified. Provider context keeps only the post-compaction tool pair (older pair
absent), while physical transcript and portable export preserve older events.
Do not claim lossless old model-context restoration across compaction. Both final
native probes pass strict external denial/positive child tracing/socket audit,
zero provider rejection, container removal. No paid inference or TUI/hook claim.

Manager has separately approved candidate test/provision pin2.1.295/full lock to
investigate documented normal gateway onboarding. The codec checkpoint above
proves only2.1.209; old sources/fixtures/evidence remain unchanged. New candidate
binary/schema/auth/lifecycle must be verified independently, without injecting
onboarding/auth state or simulating a new gateway stack without a concrete approved
protocol/fixture plan. No shared edits or support claim.
