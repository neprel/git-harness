# Exec'd helper qualification — reviewer/1

Assessed source: 4a83f3409950ae08c52ee48fcc448c32ca9d59ac.

The newly identified source route is valid, subject to existing handoff/probe
conditions. Claude supervisor.py launches Native at131, then register at179.
session._prepare_registration816/874 may recheck the previous owning adapter
when owner status is unknown or an exact launch handoff exists. Codex runtime
probe288/324 uses storage.read for its cold/dead captured-process path;
storage.read241/293 calls decode, whose _warn_fields prints to current sys.stderr.
Thus the exec'd Claude helper can emit a Codex warning after Native launch.
Do not bypass this probe: it protects previous-owner inactivity/handoff authority.

launch.py:447 starts the guarded helper argv from claude.launch.helper_argv:33,
using a fresh installed Python interpreter with ENTRY and unchanged inherited
standard descriptors. Outer `_CORE_STDERR_ENTRY` changes only the parent Python
object. Exec creates the helper's sys.stderr from fd2 again. The prior independent
ordinary child-fd2 control already demonstrates precisely that boundary. Existing
helper capture is therefore a valid partial fixture separation but has no source
guarantee of catching this route. Raw late-warning8449 after header7085 is
consistent with this route; neither raw bytes nor source inspection identify the
actual emitting process. No new dynamic-cause claim is made.

No ready existing capture boundary was identified in these paths that both reaches
this exec'd helper's Python warnings and leaves Native fd2/TTY and actual Core
launch untouched. Blanket inherited stderr redirection also redirects Native;
outer runpy redirection cannot cross exec. Wrapping/patching helper ENTRY or launch
plans in the test would change the guarded product path under test; suppressing
warnings, deleting native fields or skipping the previous-owner probe would lose
required evidence or protection. None is justified as a mere existing-helper reuse.

The authorized outer-only patch can still be reviewed for its limited semantics.
It must not be described as a complete late-warning solution or readiness proof
for a successful cycle. Under the current narrow fixture scope, retain this as a
material limitation and hold Native until manager disposition. If complete channel
separation is required, manager must determine an explicitly authorized next scope:
a concrete routing change reaching the actual helper, or an explicit change to
the fixture's native-stderr coverage. Such a change must retain diagnostics and
all owner/handoff guards and be independently reviewed. This review does not
authorize a new environment/protocol, wrapper framework, product logging system,
source edit or owner approval request. No additional mechanism has been invented.

Earlier candidate eligibility is unchanged; sufficient coverage is now explicitly
unproved. R1/R2 and DSR source review remain valid in their scopes. Historical and
hosted cause remain unproved. No reviewer source/index/Native/full-suite actions.
