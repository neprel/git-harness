# Existing Core stderr boundary assessment — reviewer/1

Source assessed: `4a83f3409950ae08c52ee48fcc448c32ca9d59ac`, read only.
Verdict: minimal reuse of the EXISTING `_core_launch_capture` at the six existing
Core `run` launches in `Cycle.run` is a valid fixture channel separation candidate.
No required cycle assertion needs to change. This is a source-backed disposition,
not approval of an unseen patch or proof of a passing native cycle.

The new local same-capture frame SHA256
`5ccaebacbbab8441fd3e746fd65f34430615e73b394bb6365eb0202ec03e61e8`
was verified and independently replayed through actual `Cycle.claude_empty_input`:
FALSE, cursor (2,37), borders/prefix/geometry valid, only prompt empty/exact match
false. Row 37 contains the Codex thread_settings warning. The corrected DSR source
alone therefore did not remove this observed rendered refusal. Actual composer
buffer, exact emission/paint ordering and historical/hosted cause remain UNPROVED.

`claude/controller.py:74-85` already implements the requested boundary. It creates
an exclusive mode0600 file, changes `-m git_harness` into the existing runpy entry,
and redirects Python's sys.stderr object for that Core process. It preserves
interpreter isolation flags, command arguments, stdout and exit behavior. It does
not dup/replace fd2. Product launch.py child creation and Claude supervisor.py:131
inherit original standard descriptors; Native diagnostics still reach its TTY.
Separate exec'd Python helpers also create their own sys.stderr on inherited fd2:
this mechanism does NOT capture every descendant's diagnostic stream. Python
threads in the wrapped Core process share its redirected stderr object.

Independent existing helper tests: **13 passed in 9.37s**, including real installed
Core help/unknown argument, exact stdout/exit/diagnostic preservation, exclusive
file and composer-region guards. Additional zero-Native ordinary control executed
the exact existing `_CORE_STDERR_ENTRY`, replacing only runpy's operation with a
synthetic Python warning plus direct fd2 write and an ordinary Python child. The
warning was preserved exactly in its file, direct and child fd2 writes stayed on
the original private PTY, and both processes verified the same original tty name.
See verification.json for facts/source hashes. No product/client execution in that
additional boundary control; no new dependency, framework or source edit.

Applicable FEATURE-005 R6 and approved CHANGE-012 FEATURE-011 R7 require actual
receiving context, completed turn/exported suffix at all switches, prefix/no-op/
provenance, normal close/ownership, mocks and confinement. They do not require
Core Python warnings and the Native composer to share the displayed byte stream.
TASK-045 explicitly permits existing console/log warnings. Capturing preserves
warnings only if retained and reviewable; do not drop the file, filter away the
warning, infer success from empty Native stderr, or ignore captured Core errors.
Use the existing helper once per unique phase path, preserve original diagnostics
and identify their paths in existing evidence. Existing sanitized-diagnostic export
rules still apply. Existing `Cycle.cli` subprocess capture is already separate.

Keep every original empty-input predicate, finite input, phase sequence, Main/Aux
quota, canonical/native equality, prefix/no-op, exit/owner and audit assertion.
No added keyboard input, redraw, extra wait/query, masking rule or oracle change is
needed to reuse this boundary. Do not wrap direct Native initialization as though
it were a Core command. Exact patch and focused ordinary controls still need review.

This narrows shared-TTY display coverage: a later passing cycle would prove the
required functional cycle with Core diagnostic capture, not that an unwrapped
interactive product TTY renders warnings cleanly. It neither fixes DSR nor proves
the warning was the sole remaining blocker. Prior DSR review, closed R1/R2 and
cancelled hosted evidence keep their original scope. Zero reviewer source/index/
Native/full-suite/CI actions; TASK-045 remains work.


## Independently verified current-run raw ordering follow-up

Original view.output8552 bytes, SHA256
1ba8c71c06d1f1babc71694f86c8b75bd58726dd96cf23b8bec8188fb324a10e.
THISrun literal/private/C1 6n all zero; historical stream remains unavailable.
Codex warnings at0,72,250,322,394,466,538,8449; firstescape610, Claudeheader7085.
Precision correction: ALL warning offsets additionally include144; developer
raw-pty-facts warning_offsets currently lists only Codex warnings. Latewarning8449
is unchanged and follows header in PTY byteorder. Emitter/paint/composerbuffer
remain UNPROVED; no allwarningsprelaunch/capturealldescendants/solecause claim.
Minimal existinghelper reuse remains an eligible candidate, not proven sufficient.
Owned cleanup receipt records incomplete interruption, all Main/Aux zero, phase0
closed/phase1 registered; never relabel as functional failure/pass. See
raw-order-verification.json. No source or Native actions.
