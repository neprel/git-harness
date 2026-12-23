# Pi launcher and v3 history research

Read-only developer/1 contribution to TASK-090. No product, profile, configuration,
registration or history was changed. No native client, Node, model request or
subprocess launcher was executed. Owner data was parsed in memory only; this file
contains structural findings and independent synthetic data, not native content,
private paths or session IDs.

## Supported findings

### Managed shell launcher: PRODUCT compatibility gap

`works/src/git_harness/harnesses/pi/launch.py:98–106` resolves `pi` from PATH,
then assumes it is the package's JavaScript entry and constructs `node ENTRY`.
`native.py:44–62` correctly requires that entry to equal the installed package's
declared `bin.pi`. The selected managed launcher is instead a shell script outside
that package. Its ancestors contain no package metadata, so `native.client_files`
raises `ValueError("Pi native package is missing")` before launch.

The observed launcher resolves its own symlinks, reads the managed version
pointer, selects that release's npm `.bin/pi`, optionally prepends its managed
Node directory to PATH, exports `PI_MANAGED_INSTALL_ROOT`, and execs the selected
binary with the original arguments. Bypassing it without carrying those decisions
would not preserve ordinary Pi semantics. The earlier manager observation was
1.10.0; the pointer now selects 1.11.0. Current selected declared entry passes the
existing package validation. Managed Node is currently absent, so the wrapper
would use the same PATH Node found by the current adapter. That last fact does
not justify ignoring the wrapper's managed-Node branch in a correction.

Independent temporary Python-only control: a synthetic declared npm entry passes
`native.client_files`; an unrelated synthetic shell launcher fails with the same
package-missing error. Nothing in either file was executed.

Minimum direction: keep the existing direct npm-entry route and add one explicitly
supported managed-launcher route. Verify the known launcher recipe/layout and its
selected declared package entry as bounded data; do not interpret arbitrary shell
scripts or search unrelated/global installations. Launch that verified wrapper
with argv (not a shell command string), forwarding the existing explicit extension
and captured resume file. This lets the wrapper preserve its own Node selection,
PATH addition, managed-install environment and exec behavior. Keep actual native
Node/package/parent/UID/cwd/profile/extension checks in `native.verify`; never
replace actual runtime identity with wrapper pathname or installer metadata.
Unexpected/changed recipe, invalid pointer, escaped package entry or missing
selected executable must return a named refusal, with no fallback to another
release. The exact supported wrapper boundary must be specified before coding.

### Selected resume: PRODUCT codec compatibility gap, not a corrupt v3 header

Private selected binding has one unique captured context. Its file is 25,597 bytes,
33 complete LF-terminated JSON records. Header type/version/SID/cwd all match the
captured source. Records comprise one session header, 28 messages, one
`thinking_level_change`, and three `context_edit` entries. The first rejected row
is 28: valid unique eight-hex ID, present valid earlier parent, but its type is not
in `history.py:43–54` or the accepted kinds at `history.py:287–291`. That explicit
`ValueError` is wrapped at line 346 as the reported generic envelope conflict.
The same decoder call reproduces the error in memory. This establishes the first
failing predicate; it does not establish the captured active leaf from file order
or guarantee that no later compatibility issue exists.

All three edit records have the same six schema fields:
`type`, `id`, `parentId`, `timestamp`, `targetId`, `replacement`.
Each target exists earlier and is an assistant message with empty content and
`stopReason="error"`; each replacement is null. No body values were retained.

Installed native sources for BOTH 1.10.0 and 1.11.0 define `context_edit`:
`dist/core/session-manager.d.ts:119–125`,
`dist/core/session-manager.js:1014–1048` validate an editable earlier active-branch
target and append the edit. `projectContextEntry:238–255` makes null omit the
model-context contribution, or replaces content while preserving message metadata.
`buildSessionProjection:259–275` chooses the latest edit for each target on its
selected compaction-aware branch. These are installed producer source locations,
not new copied implementation or a runtime version admission rule.

An edit is therefore not a generic ignorable unknown row. The observed null edits
to empty error messages contribute no portable text/tool content; recognizing
this validated no-content control with an explicit loss can repair the observed
predicate without rewriting prior canonical events or source history. Arbitrary
edits to nonempty messages/tool pairs need an explicit mapping/continuity decision;
silently skipping them or rewriting published canonical history is not supported
by FEATURE-005 R3–R5. Keep those cases as a precise refusal unless separately
approved. No malformed-file rewrite, deletion, fresh SID or cursor reset is needed.

## Independent structural reproducer

Run in `works/` with the existing Python environment; all values below are synthetic.
This only decodes bytes and demonstrates the first unsupported type predicate.

```python
import json
from pathlib import Path
from git_harness.harnesses.pi.history import decode
from git_harness.history import HistoryConflict

sid = "10000000-0000-4000-8000-000000000000"
cwd = Path("/synthetic/project")
stamp = "2026-12-23T00:00:00Z"
rows = [
    dict(type="session", version=3, id=sid, cwd=str(cwd), timestamp=stamp),
    dict(type="message", id="00000001", parentId=None, timestamp=stamp,
         message=dict(role="user", content="Synthetic prompt", timestamp=1797984000000)),
    dict(type="message", id="00000002", parentId="00000001", timestamp=stamp,
         message=dict(role="assistant", content=[], api="openai-completions",
                      provider="synthetic", model="synthetic", stopReason="error",
                      timestamp=1797984000000)),
    dict(type="context_edit", id="00000003", parentId="00000002", timestamp=stamp,
         targetId="00000002", replacement=None),
]
def read(selected):
    raw = ("\n".join(json.dumps(row) for row in selected) + "\n").encode()
    return decode(raw, sid, cwd, native_version="1.10.0", leaf_id=selected[-1]["id"])
try:
    read(rows)
except HistoryConflict as error:
    assert str(error) == "Pi v3 header or tree envelope is malformed"
    assert isinstance(error.__cause__, ValueError)
else:
    raise AssertionError("Expected current compatibility refusal")
assert len(read(rows[:-1]).events) == 1
```

## Minimum verification plan, not implementation authority

- Launcher owning controls: direct npm entry still works; exact managed wrapper
  forwards argv/extension/resume and preserves HOME/profile/custom registration,
  PATH Node versus managed Node, and install-root environment. Use synthetic
  executable stubs, never the owner launcher. Reject unknown scripts, unsafe
  pointers, missing/changed selected package, wrong declared entry and unrelated
  fallback. Preserve captured actual-process identity and stale-owner refusal.
- Codec owning controls: reproduce the synthetic failure above, then accept only
  the approved validated no-content edit case with explicit loss and stable
  physical prefix/cursor/provenance. Validate target existence, preceding ancestry,
  selected branch, editable role and replacement shape. Reject unknown kinds,
  nonempty mutations outside approved mapping, bad IDs/parents, orphan/duplicate
  tool identities, changed prefix and divergent cold continuation. Repeated
  checkpoint/resume must neither duplicate events nor rewrite native/canonical
  history; dry-run stays read-only.
- After approved scope and estimates, qualify ordinary managed Pi launch/resume
  with the supported synthetic managed layout and existing isolated mocked native
  route. Keep actual package/Node/profile/extension and native exit/history checks.
  Do not mutate or replay the owner's selected session as an acceptance fixture.

Mind: recalled NORM-001, FEATURE-005 R3–R5 and the shared adapter-preflight finding.
The package error is narrower than unsupported Pi capability. No new role note:
this linked research is the current source of truth pending the mapping decision.
