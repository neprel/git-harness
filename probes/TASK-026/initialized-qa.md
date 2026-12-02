# Initialized-profile gate and inactive publication source QA — no Native

Frozen461inputs initialized-manifest.json SHA256
3090427d379a5ae35695cd3e7dbc1b4a2089aad1c013b14e1c5f30a4173ee949.
Source scope in initialized-preparation.md. Product private helper details in
inactive-publication.md. No additional metadata variant/reset cause asserted.

- Full portable tests:2952Mac/89.92%/97.80s (inactive-macos.log) and
  2952Linux ARM/90.06%/110.60s (inactive-linux.json),12native deselected/no skips.
- Focused protocol/codec/receipt/index preservation/Core/writer guard/actual
  parser/initialized candidate workflow:96Mac+96Linux PASS; controller import
  and all461input hashes PASS (initialized-linux.json).
- Ruff src/tests and case-source checks/format PASS. uv build --no-sources PASS;
  exact106wheel+sdist source bytes/extracted registry import PASS, no advertised
  Native capabilities. inactive-package.json: wheel
  9d80f17d99444788c8cf9fbb3900d0113934593f1289f0c24fb8b60f204d8a62;
  sdist679ca9d80c9541bba2bc1082bb9a75efc5bbf0521a04226c36ab494f238f0647.
- Current wheel/sdist pass29 isolated installed distribution checks
  (inactive-distribution.log); no user environment install or publication.
- Both QA snapshots use pinned Linux ARM/no network/mounts/ports, exact current
  wheel installed locally/offline/no-deps. Native absent/0executions; containers
  removed and absence verified.

Reproduce from works/: build to /tmp/task026-inactive-dist; inactive_prepare.py
for full portable QA, initialized_prepare.py for finite case source QA, and
inactive_package.py for exact distribution source/import. Use uv run --locked.
Native execution requires original exact component/preflight review and NEW
manager finite scope for at most TWO sequential TUIs/one45s total/Main1/no-model
initialization. Only then use initialized_execute.py with required
--reviewed-source COMMIT --manifest-sha256 SHA and fresh initialized-result/.
Old admission/reference scopes are consumed. No Native currently runs. Full
public writer/Core recovery/reuse/lifecycle/TASK-026 remain incomplete. Owner
root LICENSE/AGENTS edits unchanged; MIT notice updated without removing terms.

## Successor rollback-custody correction

Withdrawnf97425e4/3090427d was never activated. Original8a982997 records R1.
See inactive-r1-correction.md: candidate byte/sidecar changes are now preserved
on guard refusal. Same finite case/protocol/metadata; new exact source binding
uses461inputs manifest1b4bb45c228271f54d99f8afda6ef46aa3a855df841937d434cab88c42d68401.
Current full2954Mac/2954Linux,98focusedMac/Linux/import/Ruff/build/exact106sources
PASS/QAremoved/Native0. New inactive-r1 package is in /tmp/task026-inactive-r1-dist;
source runner paths updated. Earlier2952/96/source/artifact results describe the
withdrawn predecessor only. Fresh original successor review/newfinitebinding
before Native; no execution by this correction.
