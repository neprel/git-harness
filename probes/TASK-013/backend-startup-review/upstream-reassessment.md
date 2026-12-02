# Session-migrate reassessment: ready CLI route versus our policy/order

Reviewer: reviewer/1. Owner-requested via manager/1; source only, no product/native
execution. CHANGE-007 remains unapproved. Current upstream main verified with
read-only git ls-remote is fefb719088dc0157b16f071065daa30434a0b980, exactly the
existing reviewed pin. No newer upstream code is needed to find this route.
Original exact files/URLs/SHA256/MIT license are retained in upstream/ and
upstream-manifest.json; LICENSE/native-test bytes also match TASK001 manifest.
GitHub API was rate-limited; raw pinned sources and git remote ref were used.

## Concrete ready implementation we should reuse/evaluate first

conversion.py supplies orchestration, not only the codecs we already adapted:

- load_opencode_session (182): version-checks CLI, exports into private temporary
  file, parses native transfer, checks returned SID. Disables auto-update/prune.
- _invoke_opencode_export (1907): v2 `session export SID --standalone`, stdout to
  private regular file, timeout/fsync/size checks. Regular file avoids native
  large-output pipe truncation. This is ready subprocess orchestration to adapt.
- _invoke_opencode_import (1883): v2 `session import FILE --directory CWD
  --standalone`, validates explicit import-success text (exit0 alone insufficient).
- install_opencode_artifact (1415): native-version/schema and ID collision checks,
  private artifact/manifest reservation, import, official re-export verification.
  Its reservation/orphan warning is analogous to our stronger existing durable
  candidate recovery; reuse ideas without discarding our verified recovery.
- _opencode_session_ids (1856): native list --standalone for collision preflight.

Pinned tests/test_opencode_v2_native.py test_pinned_v2_native_reopens_and_continues_same_session
performs import, export, native run --session --standalone and export in separate
processes with fixed localhost provider, asserting same SID and context/new reply.
This is a concrete cold-process-reopen oracle, not a hypothetical feature. It
passes model arguments explicitly; our earlier separate default-model proof
remains distinct. Source evidence does not mean we independently ran that test.

## Important correction to previous startup assessment

The ready v2 path explicitly uses --standalone, not default managed resolve.
Native ServerConnection.resolve selects Standalone.start; standalone.ts launches
owned `serve --stdio --port 0`, random in-memory password and stdin pipe lease.
ServerProcess stdio mode waits for EOF; Effect/spawn cleanup bounds owned child
lifetime. It does not need a permanent managed service or service-file discovery
for each export/import. It DOES start a native backend process; it is not offline
SQL reading and can initialize ordinary native storage/config/cache.

My earlier assessment was incomplete in not tracing upstream's explicit
standalone orchestration before recommending managed pre-start. The claim that
only an extra managed-service setup route was worth considering is not supported.
CHANGE007's particular START_BACKEND interface is a candidate under our current
constraints, not a demonstrated universal necessity or the upstream solution.
Do not approve/build it merely because our current HTTP reader needs a daemon.

## What the DB code actually provides

catalog.py _opencode_inventory (2919) opens native DB mode=ro/query_only/BEGIN,
reads session_v2/session metadata, handles duplicate IDs/schema fallback. It does
not read message/part bodies or write native OpenCode DB. discovery.py validates
IDs; actual history export still goes through official CLI. There is no ready
OpenCode offline whole-history DB reader/writer here. The separate catalog's own
SQLite registry must not be transplanted into Git Harness's no-registry design.
Readonly metadata logic is reusable only if a concrete task needs it, and is not
native writer-inactivity proof. Other harness DB adapters do not establish an
OpenCode DB migration interface. Keep official native import rather than invent
private SQLite writes.

## Which restrictions came from where

- Original FEATURE009 R1 explicitly prohibits service start during probe/send.
  FEATURE002 R5 requires probes without services/inference; SPEC disallows launching
  agents during availability/message checks. These are approved requirements,
  not upstream limitations or reviewer preferences.
- FEATURE005 R5 says --dry-run makes no changes; run--print is non-mutating.
  Upstream docs/opencode-v2.md and install_opencode_artifact explicitly allow dry-run
  native preflight to initialize ordinary native storage. Directly copying that
  behavior would change our dry-run contract, not prove it already satisfied.
- Blanket no-start from read and pure launch planning is explicit in owner-approved
  CHANGE006 bounded reconnect scope. It was introduced by our chosen design and
  then approved; it is not a general native limitation or in the original
  FEATURE009 export/import sentence. It can be reconsidered by the owner, but
  cannot silently be bypassed now. Latest change still distinguishes temporary
  standalone backend from managed service; both are starts for that current rule.
- guard/sync-before-adapter.launch and the single pure prepare path for actual and
  preview are our implementation choices. They are not session-migrate architecture
  and not prescribed as exact ordering by the original specifications.

## Smallest decision now, without defending a particular API

First evaluate adapting these existing CLI helpers and owned standalone lifecycle
inside the OpenCode package, retaining actual saved origin/SID/cwd/cursor and our
candidate/projection/loss checks. Known absolute DB selection can avoid depending
on a managed service; --standalone also bypasses managed ServiceConfig.env startup
selection. That simplification must be verified against native profile/config
behavior, not assumed to restore arbitrary profiles from insufficient metadata.
No new dependency or whole migrator/counter/catalog framework is needed.

This read/import reuse ALONE does not remove the first native writer guard:
current guard probes before history read, original probes cannot start services,
and a new standalone server's empty active map says nothing about another
backend's drain. Upstream is one-shot migration, not our live registration/writer
coordination. Keep known original/replacement writer checks; do not interpret its
successful export/list as inactivity or relax them by accident.

Therefore distinguish decisions: (a) permit scoped owned temporary native CLI IO
where appropriate and define non-mutating preview behavior; (b) define how actual
run obtains required pre-read writer evidence when no backend is running. Current
contracts may still need an actual-run-specific ordering/setup step, but it need
not be the exact managed START_BACKEND proposal. An alternative that simply
changes read/probe behavior needs explicit approval of the affected constraints,
not hidden flags. Do not remove required guards to make upstream commands fit.

Recommendation: hold CHANGE007 decision while manager/owner compares reuse-first
standalone IO plus narrow run ordering against keeping current no-start policies
with selected managed setup. State the policy difference plainly; do not present
our voluntarily stricter approved006 choices as inevitable native requirements.
A manual standalone transfer/native resume is also an existing user path, not
completion of automatic Core.run coordination. No new native campaign is needed
for this source conclusion; any next proof should target only the chosen gap.

Primary exact links:
- https://github.com/xhluca/session-migrate/blob/fefb719088dc0157b16f071065daa30434a0b980/src/session_migrate/conversion.py
- https://github.com/xhluca/session-migrate/blob/fefb719088dc0157b16f071065daa30434a0b980/tests/test_opencode_v2_native.py
- https://github.com/xhluca/session-migrate/blob/fefb719088dc0157b16f071065daa30434a0b980/src/session_migrate/catalog.py
- https://github.com/xhluca/session-migrate/blob/fefb719088dc0157b16f071065daa30434a0b980/docs/opencode-v2.md

No product/current-spec edit, native/SIP/socket/network experiment, task move or
implementation approval. Exact source fetches only; owner LICENSE/AGENTS and peer
changes preserved. Reviewer source checks ended/nativeclear.
