# Read-only source order and qualified local concern

Exact reviewed productec583942/94ab39ff, task-only cycle observer as recorded in
prelaunch-verification. No product/fixture changes or Native interventions after
one local launch. Current original wait is phase1 Claude empty input at443;
predicate false on same-capture frame241ad11e51184cd1dea7bc03d7e177149e4fa0940f30726092d763d6e649c1d3.

Codex.history._warn_fields writes native additional-field diagnostics synchronously
to sys.stderr (history.py49-57). The payload classification warning loop at249
includes unrecognized thread_settings, exactly the visible diagnostic. Core
launch.interactive calls prepare at394, whose synchronize at215 reads previous
native source through history.py1916 adapter.read_history while migrating context;
additional verification synchronize at407 also precedes child Popen447. The
ordinary launched child inherits terminal I/O. Thus pre-launch Codex history
warnings can be emitted into the SAME terminal subsequently used by Claude.
This source order is sufficient to identify a legitimate warning-emission route;
it does not prove an exact dynamic stack or that this diagnostic was printed
AFTER Claude started. No new stack instrumentation/trace was added.

Original cycle View starts Core run for the requested new harness under its own
PTY (cycle_controller.py769 onward; inherited ClaudeView constructor/pump), and
its existing cat-only Renderer replays that actual combined terminal stream.
Observer does not feed any new bytes or call screen/cursor/probe. The observed
registered Claude screen contains prior Codex context and this warning text on
the composer row, after native onboarding. The original empty-input predicate
itself captured cursor(2,37), valid borders/prefix/40rows but prompt_empty=False.
Its own frame hash equals returned predicate frame hash and cached last_frame.

Proven: a LOCAL original readiness predicate remains false because its current
observed prompt row contains warning text. Not proven: actual native composer
buffer contains typed warning text, precise warning-vs-paint syscall order,
current hosted wait/cause, or cross-platform generality. Cursor at2 is compatible
with a stale visible line and does not prove inserted input. Do not relax the
unsent-input guard or treat warning-looking input as empty. No fix/suppression/
extra Native input, redraw, cancellation or retry is performed or proposed here.
The running original local case and its currentphase receipts are retained for
manager coordination; duration is not used as a failure trigger.
