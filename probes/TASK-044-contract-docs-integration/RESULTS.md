# TASK-044 candidate checkpoint

Source: `f093d42b711200fe34f1ebd3d15f17c0765f3c8b`, exactly49 source paths in
[`r7-candidate-paths.json`](r7-candidate-paths.json). The task remains in work;
this checkpoint is not a completed submission or release approval.

Wheel SHA256: `be236afb09ce2f91551db072716758ab7544f43cc257335392b7229d19e6da48`.
The unpublished wheel is at `works/dist/task044-r7/git_harness-1.0.0-py3-none-any.whl`.
[`linux-r7-source.json`](linux-r7-source.json) records435 product files,111
source-matched installed files and the outside-product README/workflow hashes.
Root LICENSE remains `fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341`.

## Candidate results

| Gate | Actual result | Evidence |
|---|---|---|
| Portable macOS ARM64 | 5174passed,18native deselected,61warnings; total coverage90.95% | `r7-portable-macos.log`, `r7-portable-junit.xml` |
| Installed private wheel, macOS ARM64 | All5 config dry-run/idempotence/user-content/origin/invocation checks pass;0 native calls | `r7-installed-config.json` |
| Codex Linux ARM64 original selection | 1passed | `linux-r7-acceptance-codex.json` |
| Pi Linux ARM64 original selection | 1passed, full startup/reload/finalization/restore/new turn | `linux-r7-acceptance-pi.json` |
| OpenCode Linux ARM64 original selection | 4passed | `linux-r7-acceptance-opencode.json` |
| Claude Linux ARM64 original selection | Channels and imported cases pass; ordinary fails at exit971 | `linux-r7-acceptance-claude.json` |
| Antigravity Linux ARM64 original selection | Completed-turn case passes; delivery case diagnostically interrupted/incomplete | `linux-r7-acceptance-antigravity.json`, `linux-r7-antigravity-blocked-and-stop.json` |
| Shared native five-switch cycle | 1passed,0skipped | `linux-r7-acceptance-cycle.json` |
| Ruff / formatter / source whitespace | Pass | existing commands recorded in task; source commit contains checked paths only |

All native runs use private unmounted network-none Docker, original per-case
resource/confinement controls, fixed local providers and no paid inference. The
R7 image uses the same freshly resolved R1 clients for controlled correction
replays, not an older-client fallback. Exact actual versions and integrity are in
[`linux-r1-manifest.json`](linux-r1-manifest.json): Codex0.174.0, Claude2.1.337,
OpenCode2.4.6, Pi1.8.0 and Antigravity1.5.26. The existing hosted plan must resolve
latest again. Local results do not establish hosted macOS native acceptance.
All owned TASK-044 containers have been removed; no owner native process,
configuration, session or trigger was changed. The R7 source has no remaining
staged changes at the source-commit receipt.

## Concrete corrections

- Codex can publish a rollout before its exact-session index row. A missing live
  path now comes from the existing verified owner/peer and exact thread/read;
  storage still checks any index disagreement, rooted path, header and prefix.
  The original shared budget remains; cold ownership is not inferred.
- Claude accepts the observed exact manual-mode footer without the agents hint.
  Original foreground, idle,120x40 geometry, borders, cursor and exact input
  checks remain. A resumed supervisor preserves validated same-SID/cwd/home
  checkpoint context rather than refreshing its diagnostic release field.
- Pi accepts a future SDK session path before its directories exist by resolving
  the existing ancestor and retaining only missing suffixes, without filesystem
  writes. Dangling links/non-directories refuse; later path redirection changes
  the captured path. Extracted real function checks are in `pi-canonical-path.*`.
- Pi recognizes actual SDK SystemMessage instructions/tool declarations as native
  context, validates their known shape and reports `pi.native_context_message`
  loss. No portable SYSTEM role or runtime configuration transfer was added.
  Image-bearing/unknown/malformed context still refuses; physical prefix/cursor
  continuity remains enforced. Installed type provenance is in
  `pi-system-message-contract.json` and `pi-latest-role-contract.json`.
- Pi physical-origin/live-file checks exclude only observational client_version.
  Exact existing opaque origin/import prefix and fresh original owner remain.
- Existing Claude mocks now recognize only the actual semantic ToolSearch and
  sole owned-tool reminder wrappers, preserving exact payload/prior conversation,
  model, route, tool and finite-request checks. The official directory URL-list
  request gets a specific empty offline response. Parent/child acquisition
  integrity now uses the same actual verified record, not an old hash literal.
- GitHub acquisition authentication stays at data-only preparation: optional
  ephemeral BuildKit secret or preparation-step job env for official metadata.
  No job token reaches npm/native clients or reports. Current user docs omit
  concrete application release allowlists and include owner-reviewed wheel setup.

## Unresolved native gates

**Ordinary Claude:** R7 original case reached native exit but Core/helper exited
nonzero at controller971. Earlier R5 original ordinary passed. One focused R7
diagnostic original case also passed: both fresh/resume native exit0, clean=true,
original receipt present, no final-sync/stop error. Those diagnostic facts do not
erase the original failure. Its exact cause/order remains unconfirmed. No codes,
signals, time budgets or normal-exit assertion were relaxed. Diagnostic sources,
raw `claude-finalize.jsonl` and `claude-exit-report.json` remain separate.

**Antigravity delivery:** R7 watcher delivery was accepted once with no CLI error,
but the current required reply line was incomplete: native output-only renderer
showed controlled reply suffixes with leading characters absent. Timer had not
started in this run. The same current renderer had no complete watch/timer marker;
history presence was inspected only diagnostically, never as completion authority.
After these facts, only the exact owned native PID/birth/executable was terminated
to expose cleanup. Its subsequent native-exited assertion is an interruption
artifact, not a normal-exit proof. Earlier R3 was blocked later at timer; a single
focused delivery diagnostic passed with an exact current timer row and normal
exit. No Antigravity runtime/oracle edit is justified by the current evidence.
See `linux-r7-antigravity-current-render.json`, sanitized current-frame facts,
`linux-r7-antigravity-blocked-and-stop.json`, and the separate `agy-render-*` files.

Earlier Codex R2 resume-before-registration failure also did not reproduce in two
diagnostic captures or the original R3/R7 gates. It remains in evidence. Failed
diagnostic setup attempts are explicitly named `first-setup`; no acceptance relies
on them. Raw failure logs/patch/JUnit bytes are retained without whitespace edits.

No further repeats-to-green are planned. Manager will route independent candidate
and unresolved-failure assessment before hosted execution or task submission.
