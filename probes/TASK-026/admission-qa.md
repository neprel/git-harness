# Corrected native-summary import gate source QA — no Native

Frozen454inputs admission-manifest.json SHA256
8d52aac1086be1766fdb7df72fa194475776cc22d2524b816f711852e6504802.
See selection-native-correction.md and admission-preparation.md.

86focused Mac/86Linux ARM tests PASS: codecs/client/receipt/fresh publication,
real Core restore/probe/read and actual command-first parser/old-order refusal.
Ruff source/tests and new case sources PASS; format PASS. Build PASS; exact106
wheel/sdist source bytes and extracted registry import PASS/no capabilities.
Current artifacts also pass29 isolated installed distribution checks
(selection-native-distribution.log).
Artifacts selection-native-package.json: wheel2a78a32021d3087f4e2c1768b3dea699ea1e1d6a311b9021b4e8c3894585a156,
sdist0d1baee91df4f7b67385c36039c4eb178663b94c9a7d9ebf1cef0a37cec53f4d.

admission-linux.json verifies all454source hashes, installs the exact wheel
locally/offline/no-deps and imports the controller. Native artifact absent/
0executions; network none/no mounts/ports; container removed/absence verified.
Reproduce from works/: build to /tmp/task026-selection-native-dist, then
`uv run --locked python ../probes/TASK-026/admission_prepare.py` and
selection_native_package.py. No native binary is executed by preparation.

Original exact component/source review plus NEW finite manager binding is
required before ONE fresh admission-result via admission_execute.py with
--reviewed-source COMMIT --manifest-sha256 SHA. Old reference/indexed scopes
are consumed. This is a product metadata correction + fresh import/receiving
gate, not a reference-only syntax replay. Full writer/Core recovery/reuse/
lifecycle/task acceptance remains open. Root LICENSE/AGENTS unchanged.

## Independent preflight finding R1 — reviewer/1

cc268daa/2014268a is NOT accepted for native execution. The stated admission
plan requires a current same-parent fullyIdle Stop, but admission_probe's Stop
predicate only checks origin_verified and same conversation ID. It does not
check ppid==view.pid, fully_idle is True, continuation_active is False. Thus
the source does not establish its promised completion observation.

Required minimum correction: reuse those same three checks already present in
reference_probe. Probe-only change, preserve old source/manifest and publish
corrected exact binding. No product interface/requirement/new framework change.
Original developer notified; manager conditionala4ea64db has NOT activated.
Independent86tests/454committedhashes/Ruff/106packagebytes/QAabsence pass but do
not close this source mismatch. No Native executed by reviewer.

Original reviewer d3c2eee9 accepts the cc268daa summary component but returns
preflight R1: promised Stop matching was weaker than the document. Successor
source now requires actual current TUI parent PID, fully_idle is True and
continuation_active is False, in addition to origin and exact ID. These are the
same reference checks, not a protocol or product change. Both86focused Mac/Linux
and controller import rerun PASS/QA removed. Old cc268daa/2014268a conditional
never activated; successor exact source/manifest needs original review and a
refreshed manager binding before Native.
