# Installed/Core native fixture preflight: corrections required

Reviewer reviewer/1. Fixturee492a23, Native0stagingf2671aa. Productc1c595d/
wheel11a449 public source accepted50b8390; basic import inactivity still open.
No native execution cleared. Task remains with developer for fixture corrections.

R1 — first launch cannot start its private tmux server. Scenario.tmux always
prefixes tmux -N, including launch's new-session on a fresh socket. Retained primary
tmux3.3a/tmux.1 lines197-201 explicitly says -N prevents server startup even for
new-session/start-server. This is the correct product read-only policy but the
fixture explicitly creates a new private server. Drop -N only for that intentional
fixture creation; retain it for later operations. Add a fake checking creation
versus read-only argv. Independent exact frozen controller fake mirrors the
primary-source no-server contract and refuses the first command; no real tmux.

R2 — timeout skips mandatory evidence copy. Manager independently found this:
run(docker exec115) can raise TimeoutExpired; outer except then finally removes
the container, while copy exists only after a normal result. Independent source
control-flow review confirms. Use bounded mandatory finally copy before rm on
execution failure/timeout, preserving partial stdout/stderr and truthful failure
statuses. Add success/native nonzero/exec timeout/copy failure/copy timeout/remove
failure driver fakes. No need to execute another native case to verify this.

R3 — cleanup ignores advertised controller deadline. Scenario.remaining clips
normal RPCs to90s, but cleanup sleeps25*.1 then waits .5+1 per known PID without
remaining-budget checks. Exact frozen fake starts cleanup at90s with three known
processes and ends at97s; with the allowed128 tracked descendants it can far
exceed audit103/exec115. Outer caps remain hard fallback, not a90s controller
bound. Clip/reserve cleanup within existing scope and always save truthful current
state/remainder on expiry; do not increase budget. Add a deadline-expiry cleanup
fake. This is fixture boundedness, not a new process census or framework.

Reproduce R1/R3 from works/: uv run --locked python
../probes/TASK-012/owned-native-review/repro-bounds.py. Reads exacte492 controller
through one read-only Git command, executes only fake subprocess/process/time
objects; no tmux/Docker/native. bounds.json preserves results. Existing13 fakes
pass but omit fresh-server creation, controller cleanup deadline and driver export
failure paths.

Evidence-claim qualifications: current controller records common CLI argv/results,
screens and provider/native history, but does not directly record common transport
raw buffer/operation sequence inside its separate CLI child. Source plus received
exact payload can support that path; do not claim actual raw-buffer capture unless
observed. Likewise no trigger worker is created; empty worker records/clean helper
exit do not prove stopping a real original timer. Narrow the stated evidence or
coordinate a minimal existing worker check; no extra user turn/model/view is needed
or authorized by this observation. These are explicit limits, not permission to
add an observability framework or broaden the finite native objective.

Other checks complete: frozen resources/driver SHA/Git/compile, exactc1 support
archive, retained wire-source SHA, all Native0staging raw Git bytes,81installed
runtime readiness/native0/remove0 verified. Source/package acceptance50b8390
stands. Controller uses actual public registry/installed CLI without facts/adapter
patches; configuration setup is actual publicAPI, not cap-gated CLI acceptance.
Ordinary default-mode positive screen remains a checked premise, not a guessed
permission change. Protocol unknowns must stop without extra native scenarios.

Correct source/fakes/new freeze before manager's conditional TWOviews/ONEUSER+
ONEknownTITLE/2modelcalls/90-103-115/private456image case. No retry, budget increase,
owner confirmation, common/product edit or import-success claim. Reviewer native/
Docker0; owner files/peer changes/prior failures preserved.
