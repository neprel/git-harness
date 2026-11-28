# TASK-011 captured native history origin

Product7097e33 plus alias correction8434fb1 use the existing opaque
NativeSession.history_context contract. Public Adapter/capabilities stay unchanged.
No native client ran for these component checks.

## Behavior

Successful native storage reads/import verification return SID/cwd/version-bound
canonical home context. Private verified embedded discovery captures its actual
native parent's home into the same format. Known context takes precedence over
ambient HOME/CODEX_HOME; malformed, different-source/cwd/version, moved or changed
canonical origin refuses instead of falling back. A missing rollout may use the
existing exact native index/import evidence only within its selected origin.
No new index/registry/session owner or history background process is added.

An initial private storage read with no context still uses the explicitly supplied
storage environment and validates native bytes via the existing codec. This does
not attest an arbitrary live session's original home from today's CLI environment.
Core bare registration descriptors do not persist discovery's optional history
fields. Public adapter integration must resolve the actual known source/origin and
use existing shared history checkpoint context; that remains an integration gate,
not a new common contract or a claim already tested here.

The context is a data locator, not activation, writer-liveness, migration or End
receipt authority. Existing fresh exclusive rollout/import evidence, prefix and
readback guards remain. Do not infer that capturing a home permits modifying a
live native session or pairing an untrusted old callback.

## Alias correction and verification

First7097 source checks passed159focus/1981Mac+Linux, but actual isolated-wheel
materialization under macOS /var failed because this new encoder required caller
cwd already canonical (/private/var). Preserve the first package failure.8434fb1
captures the resolved launch directory and compares native caller aliases by
resolution, retaining existing storage alias support; a real symlink regression
is added. Caller-supplied saved context paths still must be canonical.

Second installed check reached the correct canonical result but its assertion
still compared against /var. Preserve that script-oracle failure separately;
corrected assertion compares resolved home, no runtime change. Final actual
isolated-wheel selective config/cold End guards/history materialize+changed-home
read all pass. All67 wheel/sdist runtime files match8434fb1. Wheel SHA:
aeb8d009bd7e892b2c1057113fa2e86364601b16fc3422c32c0425efa1d4a816.

Final160focused checks, **1982macOS Python3.13.0 and1982LinuxARM Python3.12.12**
portable checks pass with5deliberate native deselections each/no warnings; actual
branch percentages/new context module coverage in history-origin-verification.json.
Ruff/163file format/workflow lint/build/29clean distribution checks pass. All
executor checks ended/container removed/native0. Reproduce package check with
`uv run --locked python ../probes/TASK-011/history-origin-package-check.py` from
works after building exact8434fb1 source. No publication/pin/dependency changes.

## Next bounded native proof

Manager authorizes exactlytwo installed privatehelper explicitembedded new/resume
checks after original reviewer exactpreflight. See registration-native-objective.md
and registration-native-manifest.json. No execution yet. This proof tests native
production selection key/Core registration/config and refusal-only End; no public
mode/capability/lifecycle/history-resume acceptance follows from mere preflight.
