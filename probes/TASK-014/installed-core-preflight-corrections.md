# TASK-014 native preflight P1-P3 corrections

Original reviewer rejected1aec372 in native-preflight-review/review.md. This
revision changes probe drivers/checks only; productdbe827e/full/package results
remain unchanged. No native/client/SDK/model execution or new objective. Same two
sequential interactive TUIs, <=3fixed MAIN/zeroAUX/one3600s timer and existing
shared audited runner/denial controls. No new isolation infrastructure.

P1: controller work125s and separate shared cleanup15s; each native/Core check
uses the remaining phase budget. Reap is WNOHANG with <=2s remaining budget,
unreaped/forced cleanup is failed evidence. Per-view errors cannot skip other
owned cleanup/report. PartialTTY and descriptor close occur in finally even if
reap fails. Timer's captured PID/birth must positively end after A's normal exit,
independent of worker metadata. Failure cleanup addresses only that known worker.
Host command timeouts preserve partial stdout/stderr and an explicit timeout
record. Primary failure is not replaced by export/cleanup errors. Removal still
runs after failed export. Audit150s, outer execution180s; bounded setup/install/
export/removal commands are listed in the preflight. No blocking waitpid remains.

P2: exact three expected MAIN vectors are validated before fixed responses.
Require modeltest, streaming and ordered exact user/assistant values, retaining
Unicode/newline/slash payloads. Native string and text-part forms are supported;
no tool/unknown-role/extra/duplicate/AUX conversation receives a permitted reply.
Reviewer's one-user reversed substring counterexample now fails. Canonical A's
entire event prefix must equal B's preserved prefix; exactly two new events must
have exact user/assistant values, Pi/B provenance and authoritative source.
Finalizer must preserve those events/source and imported native prefix, and A's
preserved native bytes stay unchanged. Save canonical before/after/finalized data.

P3: host binds all reviewed resources/artifacts to the frozen manifest before
creating a client container. Container entry rechecks active driver hashes, wheel
SHA, distribution1.0.0/site-packages origin, loaded Git Harness module paths and
all91Python/TypeScript runtime files against exact wheel bytes before any client
launch. Provenance and per-file hashes are retained in the report. No version/
help/native replay is added.

From works/, source-only verification:

```sh
uv run --locked pytest -q --no-cov ../probes/TASK-014/test_installed_core_controller.py
```

42pass in controller-preflight-corrected-final.log; Ruff check/format pass. Earlier
10/34/40 snapshots/logs remain historical. Tests execute only Python PTYs, AST
helpers, unpacked wheel bytes in private test directories and fake Docker
transport. They cover non-reaping and reap failure, view failure isolation,
live/unknown/dead captured timer, export plus primary timeout streams, ordered
payload forms/counterexamples, canonical value/order/source, wrong installed
resource/origin/hash/metadata, and prelaunch frozen-script mismatch. No native
process is launched by these checks. Exact updated hashes are in
installed-core-preflight-hashes.json. Return to original reviewer before manager
clears one finite native execution; no task/capability acceptance is claimed.
