# TASK-015 first actual cycle stopped before first registration

Exact frozen ca782e4c/wheeld817/image50eda input and111 installed checks passed
inside the single private network-none Linux ARM container. Actual pytest failed
in3.73s; total driver5.161327s. Controller reached initial Codex starting stage,
then foreground exited before required evidence. Source setup had produced the
controlled two-event fixture. All six Main counters zero, all auxiliary counters
zero, discovery zero, provider requests/rejections empty. No completed Native
view/switch/context/suffix is claimed. Forced cleanup false; runtime unchanged.
Original report remains incomplete/controller exit1, not a passed audit/cycle.
Audit trace36078bytes and actual isolation denial controls are retained.
Export0/remove0 and actual absence true for99b99cdf1c568c9c2e4fd5d075305259949976fbb4d4947bad1f1989bc0eb68a.
Raw evidence is in native-cycle-result/; no unchanged retry.

Offline source inspection finds a concrete test-driver target inconsistency:
Cycle constructs Target(work/agents/developer/1/.sessions/cycle.json, nestedcwd),
but passes the registration FILE as public --target. Public resolve_target
correctly interprets an explicit file's parent as launch cwd: nestedcwd/.sessions.
The configured profiles and seeded Native origin use nestedcwd. A directory
--target nestedcwd resolves the SAME registration file and correct nestedcwd.
This mismatch is reproduced directly without Native. The original run retained
no terminal error text, so its exact emitted failure reason is unproved; do not
claim an observed particular product error code or Native internal cause.

Minimal fixture correction: public run and both sync calls pass nestedcwd as
directory --target; all owning internal API requests retain exact registration
FILE. No product/default/target-resolution change. A regression intercepts the
actual Cycle.run launch before Native and resolves its actual public argument,
proving same descriptor and exact configured nested cwd; explicit-file negative
is retained.42controlsPASS0.35s/Ruff PASS. Premature failures now record foreground
status and output SHA only, never raw Native logs/profile/provider bodies.

Current frozen manifest: 6c1ed1f3cabe4ed4480e273292cd27f7352bcd75ff38201f890c27ae533d5e82.
Wheel/sdist111runtime unchanged. Original review of this concrete correction and
qualification precedes any corrected finite invocation. Same prepared image,
view/request budgets and isolation/audit/export/cleanup scope; no extra pair or
additional source/model launch is added.
