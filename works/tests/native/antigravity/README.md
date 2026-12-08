# Latest Antigravity acceptance

This opt-in test uses the **current installed wheel**, two sequential ordinary
latest Antigravity CLI TUIs, four fixed local model replies and at most two exact
known title requests. It refuses an unverified platform, changed artifact or unexpected request.
It requires private Linux ARM64 Docker with network `none`, loopback enabled,
`strace`, `tmux` as a display-only renderer and the existing test dependencies.
The Native processes have no TMUX environment and their own PID/birth/cwd binding.
No paid provider or host profile is used.

Resolve the latest official release and download its platform archive. Provisioning
checks the published archive digest and extracts the executable without running it:

```sh
uv run --locked python tests/native/antigravity/provision.py \
  --destination /private/new-antigravity --output /private/manifest.json
uv run --locked --no-sync pytest -o addopts= -m native \
  tests/native/test_antigravity.py --native-manifest /private/manifest.json
```

Install the current wheel in the test environment first. The controller verifies
that product imports resolve from site-packages. The repository's `src` directory
must not replace the installed product. Default portable collection excludes this
test. The resolved client is a direct artifact, separate from the npm client provisioner.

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

The maintained functional fixture waits for the required readiness, response,
input and normal exit events. The containing CI job supplies the hang watchdog;
there are no additional per-step, CLI-wrapper, controller or capsule expiry layers.
Deadline behavior is tested with controlled time or explicit I/O boundaries.

Public CLI defaults, hook/status budgets, negative timeout tests, timer8s interval,
provider quotas and every functional assertion remain unchanged. The3s test-only
callback observer no longer hashes the same executable on every event: capsule
verifies the resolved artifact before launch, Actor binds the actual owned
PID/birth/cwd/path, and each callback still verifies live identity, path/cwd,
ancestry, Native SID and completion flags. Product process and ownership checks stay intact.
Native HOME/config/state is private and no artifact-verification cache is added.

The first-response barrier waits for the explicit release event;
cleanup still releases it, without adding a request or changing context/response
quotas. Earlier qualified passes and failed macOS runs remain exact-source
historical evidence. This fixture policy does not establish additional Native acceptance.
