# TASK-014 finite discovery evidence review

Reviewer reviewer/1, 2026-11-28. Exacte01ccc9bcc66a3cbc3e8d557b2b0f3b5b6f393bf.
Verdict: source/evidence supports the qualified findings. No correction to those
findings. This is not acceptance of the four-case test, full discovery/config
integration, owner authority or TASK-014. The first case remains FAILED.

Manager explicitly restricted review to source/evidence because the four-launch
budget is exhausted. No native client, container, provider or fifth launch was
started during this review. No original artifact or product code was changed.

## Independent static checks

Read task scope, findings, seven-file discovery manifest, both exact scripts,
controllers/generators, recorder, source-discovery manifest, reports, commands,
per-case traces and raw terminal captures. `verify-evidence.py` independently
reads immutable Git objects, checks all manifest/source hashes and both embedded
controllers/extension against their retained files, compiles Python without
executing the probes, checks165 packaged JS hashes per script, binds script/driver
digests and validates report/case oracles. It applies the unchanged reviewed
audit parser to retained traces without executing native code.
[Results](verification.json). Reproduce from works/:
`uv run --locked python ../probes/TASK-014/discovery-review/verify-evidence.py`.

| Case | Supported observation | Result |
|---|---|---|
| developer/1 default | Rendered idle nested TUI, no recorder callbacks; readiness never completed | FAILED, forced-9; no quit |
| developer/1 explicit -e | Exact root extension path/hash, nested cwd, matching PID/birth, factory/start/quit | PASS0 |
| reviewer/2 default | No extension callbacks for5.014s after rendered readiness | PASS0 |
| reviewer/2 explicit -e | Exact root extension path/hash, nested cwd, matching PID/birth, factory/start/quit | PASS0 |

Both initial and corrected raw captures render `pi v0.80.6` after ANSI removal.
The initial raw bytes do not contain that contiguous string; its controller
tested raw bytes, recorded no ready interval or quit action, and force-killed
its child. This independently supports the reported controller defect and does
not repair its normal-quit gap. Remaining script runs exactly three cases and
does not retry developer/1 default. Total native_root_commands is1+3=4.

Explicit cases identify the same root-local recorder SHA256
9a2d22a9ad45d3aa4e69033a337b17f1c174e7b900632fec47257b03cd8a1b6a,
loaded real path `/tmp/task014/work/.pi/extensions/git-harness.ts`, nested
process cwd and native context cwd. Controller child PID/birth matches factory,
startup and shutdown records. Each waits at least5s after rendered readiness,
then quits normally; no resource cleanup beyond recorder lifetime is claimed.
The three remaining cases run sequentially in one fixture HOME, not separate
fresh HOME tests. PID-scoped event filtering prevents earlier logs from being
credited to a later case.

Both drivers bind image71f4d2/sourcea65334f, no mounts/network-none and container
removal; initial exit1 remains distinct from remaining exit0. Exact scripts verify
entry/Node/addon and165 root JS digests and invoke unchanged denial/positive-child
audit controls before each TUI root. Retained traces pass that same parser and
both provider records are empty. This is inspected executor evidence, not a new
independent dynamic audit/preflight run. No version/help or hidden retry root is
included in the recorded four native invocations.

## Loading instructions and limits

Pinned packaged docs explicitly document `pi -e ./path.ts` as temporary CLI
loading, while auto-discovered locations are the reload-capable placement.
Package-manager source uses cwd/.pi as project base and extensions below that
base; ancestor skill discovery is separate. These retained source files match
the discovery-source digest manifest.

The narrow tested instruction is: launch from the intended nested directory and
run `pi -e /absolute/project/.pi/extensions/git-harness.ts`. In the offline
fixture only, extra provider/model/offline flags and private models.json are test
configuration. Do not change cwd to the root or present that provider setup as
product defaults. Do not assume ancestor extension discovery from these cases.

No trust dialog was observed in the four captures/actions. The controller has a
normal session-only trust branch if presented; it injects no trust store or
policy. Absence of a dialog is not proof of project trust, nor evidence of
automatic extension inheritance. Explicit -e is supported native CLI loading.

Default absence is bounded, not universal. The first default case has neither a
completed5s-after-ready oracle nor normal quit. Symlinks, persistent installation,
reload of an explicit extension, arbitrary projects/platforms and config output
are untested. No registration/send/socket, Core owner, exclusive writer, live
leaf, storage or positive admission authority follows. Prior codec/socket/reload
verdicts remain unchanged; TASK-014/018 stay incomplete. No next native loop is
scoped. LICENSE and peer work preserved.
