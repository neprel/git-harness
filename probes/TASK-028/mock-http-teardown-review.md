# TASK-028 accepted mock-owned socket teardown source correction

SOURCE ACCEPTED — reviewer/1, exact930e6ae1. Manager-authorized minimal
OfflineProvider ownership correction only; no hosted cause or Native acceptance.

Independent immutable snapshot4117 PASS/18 Native deselected/61 warnings,
90.67% branch coverage/123.10s. Focused provider/cleanup/isolation90 PASS8.68s;
Ruff/format3/workflow lint PASS. Initial focused command path typos ran zero
tests and were corrected; they were not product failures. Full/focused logs
and ordinary scalar evidence retained adjacent. No package rebuild needed:
product/resources/packaging/dependencies unchanged; preceding111-file/29 clean
install checks remain scoped valid.

Independently reproduced old partial-line counter before fix (93fca6ab): socket
timeout1 alone does not bound incomplete reads when bytes continue arriving.
Actual proxy daemon idle close RETURNS; provider idle times out/returns; provider
partial-line close blocks after1.4s until controlled release. ALL known threads
were joined after release. No attribution to historical hosted Native stages.

After exact930, the same ordinary partial-line teardown returns and its known
non-daemon handler joins BEFORE client release. Proxy behavior remains unchanged.
Passing actual tests also cover idle, partial body and pending scripted response,
server/handler joins, empty owned connection set and repeated successful close.
Existing normal wire/request/parser tests pass. Race/error controls verify all
owned snapshot objects attempted, EBADF/ENOTCONN tolerated, unexpected error
fails after parent close, constructor failure closes listener without replacing
its original exception, foreign object untouched. Body TimeoutExpired,
RuntimeError and KeyboardInterrupt object identity survives cleanup OSError;
fixed type-only note excludes private details. Cleanup error alone fails.

Source get_request records only objects actually returned by this provider's
accept operation. shutdown_request always discards its object after original
close. Lock protects set/snapshot, and is NOT held across socket shutdown or
handler joins. After existing shutdown stops serving, server_close applies
SHUT_RDWR to this set only, then retains original non-daemon parent joins.
No daemon masking, process/global socket census, provider deadline/budget increase,
new dependency or product lifecycle substitute. Context original release →
shutdown → close → server join5 sequence remains; join is attempted on close
error, and secondary cleanup failure cannot replace existing primary Exception.
This addresses the reproduced accepted-I/O teardown, not an all-failure-mode
runtime completion guarantee.

Independent AST controls: entire HTTP Handler identical; provider class restores
to baseline by removing ONLY three lifecycle methods/two initializations.
Product, Native cases, scripts, timing ledger and workflows exactly equal e1d8.
Original upstream notices unchanged. Shared TLS fixture ordinary control rerun:
unprivileged wildcard443 under verified unchanged confinement, canonical-name
verified child TLS, wrong-name refusal, IPv4/IPv6/DNS child denial, HTTP0 and
fixture joined PASS. No owner host/OS mutation or Native client.

Codex actual0807/2b67748 and Claudeedaaf000 failures stay unaccepted/unknown
within recorded evidence. No new Native/retry/dispatch permission, budget/guard/
quota change or broad diagnostic snapshot follows. TASK028WORK/016held;
Agy/OC/Pi partial actual acceptances retained. Peer task append left unstaged
because task was already peer-dirty; preserve next owned metadata commit.
Reviewer changed only review evidence/task metadata, preserving LICENSE/AGENTS
and all peer work. Reproduce from930 immutable archive, works/: uv run --locked
pytest -q; focused three modules --no-cov; Ruff/format; scripts/lint_workflows.py;
probes/check_mock_http_teardown.py --after and check_darwin_tls_bind.py.
