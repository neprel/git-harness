# Minimal cursor drawing correction

Manager authorized source correction after third actual Core failure4aa9c2c,
independently qualified4da60b8. Actual readonly raw geometry returned
120/40/2/37/cursor_flag0 fourteen times with commonforegroundTrue. Current
_geometry requiredflag1 and stopped before actual frame capture. FEATURE-003R3
requires exact input/prompt/ownership/ready submission; FEATURE-008 permits verified
safe tmux. Neither requires physical cursor drawing. Removing that implementation
constraint does not change the approved interface or infer later guard success.

Productb89b6c1 accepts only known visibilityflags0/1 and validates four ASCII decimal
geometry fields, positive dimensions and in-bounds cursor coordinates. Drawing flag
is not part of geometry stability; position and dimensions remain stable-required.
All native idle/profile/owner/birth/foreground/two frames/pane/input/border/footer/
post-paste and separate Enter protections remain. No other production change.

20 added meaningful checks cover retained actual geometry0, known drawing flag
changes, unknown/missing/extra flags, zero dimensions, out-of-bounds/negative/
nondecimal coordinates and hidden-cursor screen/position/layout/busy refusal.
62 focused tests pass without global coverage collection. Initial focused invocation
passed62 but failed whole-package85% coverage because only two modules were run;
retained cursor-geometry-focused.log, corrected focused-r1.log uses --no-cov.
Whole-package portable coverage is verified separately; no claim the initial
command succeeded. No native client invoked by these source checks.

Full Mac/Linux portable checks, build/parity/distribution and independent original
source review precede updated observer/fixture preflight and any fresh manager
native scope. No current execution scope remains. Public capabilities/import gap/
normal Core delivery/resume/finalization and TASK-012/018 remain open.
