# TASK-027 bounded portable prototype

2026-11-30, developer/1. Scope: manager authorization `3bacfe5`.

All 26 portable cases pass. Ruff lint and format checks pass on the three probe
modules. No product source, dependencies, capabilities or current specifications
changed. No Claude, native SDK, model request or owner profile was used.

## Evidence and reproduction

From `works/`, using the existing locked development environment:

```sh
uv run pytest ../probes/TASK-027/test_portable_channel.py --no-cov -o addopts='' -q
uv run ruff check --isolated --select E,F,I,UP,B,SIM --line-length 100 --target-version py311 ../probes/TASK-027/portable_channel.py ../probes/TASK-027/tls_bootstrap.py ../probes/TASK-027/test_portable_channel.py
uv run ruff format --check ../probes/TASK-027/portable_channel.py ../probes/TASK-027/tls_bootstrap.py ../probes/TASK-027/test_portable_channel.py
```

Final results: [tests](portable-final.log), [lint/format](portable-lint.log).
Preserved initial run: [3 failed, 20 passed](portable-initial.log). Two fallback
cases supplied the wrong fake endpoint key; corrected registration uses Core's
`tmux_pane_id`. Python's strict TLS verification rejected the initial certificate
without authority key identifiers. Generated CA and leaf identifiers are now
complete; TLS verification stays enabled. The intermediate
[23-case corrected run](portable-corrected.log) passes. Three additional cases
check revalidation of captured fake birth, profile and target.

## What the prototype establishes

- [portable_channel.py](portable_channel.py): a real Python stdio child completes
  initialize/initialized and ping with the proposed legacy MCP revision and
  channel capability. Malformed lines, initialization ordering and unknown
  requests have bounded tests. This is a minimal proposed subset, not a complete
  MCP implementation or native SDK compatibility result.
- Fake facts exercise parent PID/start ticks/UID/domain/executable/cwd/SID/ppid
  matching, target selection at parent cwd and captured scope revalidation.
  Parent environment is an explicit injected input. This does not implement or
  prove actual parent inspection, environment capture or native ownership.
- Configuration reuses existing JSON edits, preserves other MCP entries,
  validates without writing, is idempotent and refuses a conflicting owned name.
- Actual common `deliver` uses the existing fake harness, temporary Core
  registration and a fallback spy. Before initialization or on an owner mismatch,
  no channel write occurs and fallback runs once. A write or simulated partial
  write error returns UNCERTAIN: one attempt and no fallback. Unicode, multiline,
  slash text and the complete `--from` envelope survive unchanged. Busy state
  uses a fake safe queue declaration; actual busy admission is unproved.
- [tls_bootstrap.py](tls_bootstrap.py) reuses OfflineProvider with a local TLS
  handler and disposable certificates from existing OS OpenSSL. Source-supported
  rollout/policy bodies pass verified HTTPS. Untrusted CA and wrong hostname fail
  verification; wrong dummy credentials and unexpected routes fail. The Python
  client connects only to loopback with canonical SNI/hostname checks. No DNS,
  global TLS or account settings change. Server threads are joined. Private keys
  remain temporary and are not checked in. This is not native bootstrap success.

## Proposed product boundary and remaining proof

Keep the prior [binding design](bootstrap-and-binding.md): one native-owned MCP
stdio child with bounded local ingress and existing metadata/registration/config
machinery, exact captured scope and no common API/schema change. Preserve the
existing Core-owned helper and original receipt. Product code must collect and
revalidate real parent facts and current registration before write; injected
probe facts are not proof. The prototype has no HTTP ingress or product
registration lifecycle implementation.

No channel write establishes native admission; preserve UNCERTAIN and never
retry/fallback after possible admission. Direct SessionEnd/MCP EOF ordering and
persisted `isMeta` behavior remain unresolved. EOF alone is not native exit.
No history codec change is justified by these tests.

Original reviewer assessment precedes coordinated product work. Native execution
needs a separate exact preflight and manager scope. TASK-027 remains incomplete;
accepted TASK-012/025 and root LICENSE are preserved.
