# Preserve candidate touched by a newly active Native writer

Successor to withdrawnf97425e4; original reviewer8a982997 independently reproduces
the self-detected R1 in both same-inode extension and SQLite WAL creation cases.
Original exact source/evidence and unactivated conditional are preserved.

Before commit the old rollback removed our created inode even if a newly active
writer had already changed that same file or added a SQLite sidecar. The narrow
correction removes the candidate only while original complete bytes and inode
still match and no unexpected WAL/SHM/journal exists. Changed bytes or sidecars
are preserved; existing row/cache rollback still does not clobber external cache
changes. Native admission/authority is not inferred and an uncertain write is
not repeated. No metadata, public interface, dependency or case-scope change.

Two regressions actually append bytes/create a WAL marker after publication and
then make the guard refuse the newly active writer. Both verify the candidate
and native change survive. Existing tests cover Native rows/FTS/indexes/unknown
cache preservation, initialized empty index, collisions, cache foreign mutation,
real committed-but-lost-confirmation and FIFO refusal. Thirteen selection tests.

Current verification:
- Full portable2954Mac/89.94%/100.45s (inactive-r1-macos.log) and
  2954Linux ARM/90.06%/120.01s (inactive-r1-linux.json),12native deselected/no skips.
-98focusedMac+98Linux/current controller import and all461case input hashes PASS
  (initialized-linux.json); both QA containers removed/absence, Native absent/0.
- Ruff/format/build/exact106wheel-sdist source bytes/import PASS. Rebuilt
  inactive-r1-package.json: wheeldbe0ccd630312472aa8477658fb62afbd3c6e18ecf3891346da3dd87dbf2d9e8,
  sdist74ed69c6f7863c9ed3236661125c9951ddfab740fa00656c707546ff7eebf314.
- Current rebuilt artifacts pass29 isolated installed distribution checks
  (inactive-r1-distribution.log), no user installation/publication.
- Product full-QA manifest inactive-r1-manifest.json SHA
  d5c2cce3505319e3b2bff08d722e0db493a237a777f642db9dc488677432a0c2.
- Finite case source initialized-manifest.json SHA
  1b4bb45c228271f54d99f8afda6ef46aa3a855df841937d434cab88c42d68401.

Same proposed ONEcapsule/TWOsequentialTUIs: normal no-model initialization,
known old owner dead, guarded product insertion preserving existing Native empty
index, exact-ID receiving/Core/message/Main1/read4/101/prefix/currentfullyIdleStop.
One45/60/85 bounds/audit/checkedfiles/cleanup unchanged. NO Native execution.
Original exact successor review and refreshed manager binding are required.
Oldf97425e4/3090427d never activated. Public writer/recovery/reuse/lifecycle and
TASK-026 remain incomplete. Root owner LICENSE/AGENTS edits remain untouched.
