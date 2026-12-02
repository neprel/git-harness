# Pinned Antigravity acceptance

This opt-in test uses the **current installed wheel**, two sequential ordinary
Antigravity CLI 1.5.20 TUIs, four fixed local model replies and at most two exact
known title requests. It refuses a different platform, artifact or request.
It requires private Linux ARM64 Docker with network `none`, loopback enabled,
`strace`, `tmux` as a display-only renderer and the existing test dependencies.
The Native processes have no TMUX environment and their own PID/birth/cwd binding.
No paid provider or host profile is used.

Supply the already downloaded official Linux ARM64 artifact matching `pin.json`.
Provisioning validates bytes without executing or downloading the client:

```sh
uv run --locked python tests/native/antigravity/provision.py \
  --binary /private/antigravity --output /private/manifest.json
uv run --locked --no-sync pytest -o addopts= -m native \
  tests/native/test_antigravity.py --native-manifest /private/manifest.json
```

Install the current wheel in the test environment first. The controller verifies
that product imports resolve from site-packages. The repository's `src` directory
must not replace the installed product. Default portable collection excludes this
test. The client pin is a direct artifact, separate from the npm client provisioner.

The retained full composition (`full_case.py`, six fixed Main) tests actual busy native `message --from .` admission,
queued context, disabled-history preservation, explicit history enable, an idle
message with automatic completed-turn checkpoint, created-file watcher and timer
notifications, Unicode context and replies, worker preservation and exact worker
stop. A second regular launch receives a real Core-created Native candidate with
portable user/assistant/compatible-summary prefix, completes a new turn, checkpoints
before explicit sync and proves repeated sync is a no-op. Both actual Native
children must exit normally with code zero. The test observer records callbacks
only; it cannot invoke or replace the generated managed checkpoint command.

Checkpoint reply content is checked in coherent read-only Native assistant history for the
captured session. UI predicates are used for consent, literal seed input and normal
quit confirmation; post-submit progress does not require full-frame reply text.

The separate delivery case uses one ordinary TUI and five fixed Main replies.
Watcher and timer completion require the exact displayed reply, a new verified
fully-idle/noncontinuation Stop, the same current owner/SID and current idle.
After exact worker cleanup and normal Native exit, export must preserve all
readable persisted Native events in Core, including prefix, ordering, provenance,
unique identities and codec loss counts. This mode can display trigger events
that Native does not persist, even after exit. The count of such controlled
events is reported explicitly; the test never reconstructs them from the screen
or promises lossless persistence of every displayed turn.

The default final checkpoint case skips the already accepted sender/busy/watcher/
timer phases. A nested natural seed turn proves disabled history; explicit sync
enables it, then a second natural user turn must checkpoint automatically before
manual sync. Each fresh launch first establishes its actual original registration with a natural
turn. Public sync enables/checkpoints that history before the next natural turn
must append automatically, repeat no-op and exit normally. Compatible
import/summary context belongs to the separate accepted history component. Prior full-component source and
qualified evidence remain separate; this minimal case does not reopen those gaps.

The portable input adapter and synthetic source are test fixtures. All Antigravity
storage, writer, registration, probes, public commands and checkpoint behavior use
the current product. This does not claim cross-harness routes, automatic Native
compaction, every terminal layout, hosted CI or other platform support. Previously
qualified identity, approval and terminal fallback results are separate evidence;
this test does not replay their UI variants.

Only controlled callback facts, fixed-provider request hashes/schema facts and
network syscall destinations are exported. Temporary Native profiles, generated
local credentials and provider bodies are not exported. Any unexpected request,
uncertain state, missing available source data, missed required checkpoint or
non-normal exit fails the finite test.

The Gemini response-envelope recipe derives from session-migrate
`fefb719088dc0157b16f071065daa30434a0b980`, `offline_provider.py` (MIT), whose notice
is retained in `tests/support/LICENSE.session-migrate`. Accepted TASK-026 recipes
for sender, trigger and summary context supply the bounded test behavior; no
historical product snapshot, pass fixture or probe module is imported at runtime.

The maintained functional fixture uses one composed finite watchdog on both OSes.
It includes the existing45s per Actor setup reserve (up to config/prime/owned launch),
each actual20s CLI wrapper outside setup,15s per fixed MAIN observation, worker send,
Native/history read and normal-exit observation, plus the first8s timer interval.
The full legacy composition also includes its writer3+sync5+reuse5 preparation.
Checkpoint counts are2 Actors/5 CLIs/4 MAIN/0 worker sends/4 reads/2 exits;
delivery1/8/5/2/3/1; full2/10/6/2/5/2. Receiver setup has no prime; its existing
45s reserve is conservative. These are fixture allowances, not product SLAs or
an upper bound for arbitrary polling/scheduler delays.

Controller bounds are340s checkpoint,378s delivery and536s full; capsule
finalization adds15s (355/393/551). The existing two-case acceptance/adapter
aliases get355+393+15=763s. Other clients/suites and isolation-only keep120s.
The dedicated Mac job gets20minutes, matching the existing Linux job, for
provisioning plus the composed two-case watchdog. No new phase/deadline resets.

Public CLI defaults, hook/status budgets, negative timeout tests, timer8s interval,
provider quotas and every functional assertion remain unchanged. The3s test-only
callback observer no longer hashes the same executable on every event: capsule
verifies the full pinned artifact before launch, Actor binds the actual owned
PID/birth/cwd/path, and each callback still verifies live identity, path/cwd,
ancestry, Native SID and completion flags. Product full SHA checks stay intact.
Native HOME/config/state is private and no artifact-verification cache is added.

The first-response barrier waits only until the same finite controller deadline;
cleanup still releases it, without adding a request or changing context/response
quotas. Earlier qualified passes and failed macOS runs remain exact-source
historical evidence. This timing policy does not establish macOS acceptance.
