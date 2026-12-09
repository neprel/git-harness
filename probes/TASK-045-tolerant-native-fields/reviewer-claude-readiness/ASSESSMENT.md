# TASK-045 qualified local Claude readiness assessment

Reviewer reviewer/1; manager-requested DATA/SOURCE assessment while sole hosted
watch48191838550 continues. Productec583942/94ab39ff; qualified local refreshed
acquisition is NOT asserted byte-identical to hosted acquisition.

Verdict: confirmed LOCAL rendered-readiness blocker, no demonstrated typed-input
or hosted-cause finding. Preserve empty-input/refusal guards and visible warnings.
This evidence is sufficient to reject a warning-string-ignore oracle shortcut;
it is not sufficient to choose a particular paint-order/buffer fix or to call
hosted execution failed. No CI cancel/retry or new Native input by reviewer.

Independent verification: all5 submitted evidence manifest hashes match. Original
frame.txt SHA256241ad11e51184cd1dea7bc03d7e177149e4fa0940f30726092d763d6e649c1d3
matches predicate input hash, cached last-frame hash and finding.json. The SAFE
DISPLAY derivative has DIFFERENT hashaf7563b6; it is not substituted for raw
predicate bytes. Cursor2/37 comes from original at_empty_predicate record.

Replayed actual existing Cycle.claude_empty_input method on EXACT raw frame using
only recorded cursor, no TUI/Native/process/probe. It returnsFalse and reproduces
its recorded facts:40rows, valid cursor/upper+lower borders, prefix❯NBSP allTrue,
only prompt_emptyFalse. Row37 contains literal warning: Codex read_history:
additional native field 'thread_settings'. A counterfactual DATA COPY replacing
only that rendered row with bare❯NBSP returnsTrue, isolating the failed conjunct.
That counterfactual is NOT a proposed oracle rule, screen edit or buffer proof.
replay.json retains exact checks/source hashes.

Source confirms a legitimate output route: codex.history._warn_fields prints
synchronously to sys.stderr; its payload classifier can emit thread_settings.
Cycle View starts Core run under its PTY, then existing Core launch.prepare/
synchronize and verification synchronize precede child Popen; the launched TUI
inherits terminal I/O. Thus Codex diagnostics can share the terminal/renderer
later occupied by Claude. Current launch.py/history.py/cycle_controller.py hashes
match reviewed94ab39ff. This route establishes neither the exact emission stack
of the captured occurrence nor before/after-paint syscall order. Multiple
producers/other lifecycle paths are not ruled out by source order alone.

What this proves: phase1 registered local case reaches original wait443; its
actual readiness predicate refuses the observed nonempty rendered composer row.
Preserved phase0 completion/Agy initialization facts remain executor evidence.
It is not a malformed required Native field or failed prefix/admission proof.

What remains unproved: actual Native composer buffer contains the warning as
input, exact warning/Native repaint ordering, whether real terminal and replay
renderer differ, exact hosted wait/state, hosted resolved Agy identity, or sole
cause of either hosted delay. A visible overlay is compatible with cursor2, but
cursor alone cannot prove actual buffer state. Untagged cached invalid_registration
and previous Codex idle probe are not current Claude failure classifications.
No phase1 user turn was sent under false readiness; no completed cycle/pass.

Minimum disposition before any correction: keep the exact input/permission/
foreground gates intact; do NOT strip warning-looking text or accept any row
starting❯ as empty (a real user can type that text). Keep approved drift warnings
visible through existing console/log routes. The concrete integration target is
shared diagnostic output versus Native foreground display/handoff, not a new
schema/security requirement or a warning-suppression allowlist. A specific
product-versus-renderer/fixture change needs evidence of that stream/paint
boundary using existing controlled data where available; this snapshot does not
supply it. No new logger/framework/trace/monitor, Native query/input, timeout or
replay requested by this assessment. Manager owns any correction/local cleanup/
hosted disposition. Duration alone supplies no failure or cancellation basis.

No reviewer source/index/fulltests/native/client/config changes; one offline
predicate replay only. Sole standard ghwatch remains ACTIVE and reports no new
actual failedjob/step at assessment time. Local finding does not replace hosted
results or cancel required fresh CI. Prior R1/R2 diagnostic scope approvals remain
as their local data assertions; this new integration limit stays explicit.
