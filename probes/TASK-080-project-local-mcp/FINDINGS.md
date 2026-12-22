# TASK-080 local MCP configuration findings

Developer/1,2026-12-22; candidate7015b8c24f733ef49fb93b3fdfbd67b93a2903b5 (runtime1853c3d7 plus invalid-config guards; accepted079f20fb273). Scope is project-local configuration/actual MCP calls, not historical owner failure attribution or final release qualification.

## Current local configuration

Current official docs: [Codex project layers](https://developers.openai.com/codex/config-basic), [Codex MCP](https://developers.openai.com/codex/mcp), [Claude project scopes](https://code.claude.com/docs/en/mcp), [OpenCode V2](https://opencode.ai/docs/mcp-servers/), [OpenCode discovery](https://opencode.ai/docs/config/), [Pi](https://docs.earendil.com/pi/latest/mcp), [Antigravity CLI](https://antigravity.google/docs/mcp/?tab=cli). They support the adapter-local formats now used in code. Documentation establishes interface shapes, not actual native compatibility.

## Native Linux observations

Existing provisioner acquired latest verified clients in a private Docker image without executing a client during network access. Actual executions used network-none/init/2CPU/2GiB/256PIDs/cap-dropALL with existing SYS_PTRACE+NET_BIND_SERVICE allowances, new empty private profiles, selected nested Git project folder agents/assistant/1 and custom state-custom/recipient.json. No owner profiles, credentials, paid inference or existing fleet sessions used.

Actual Codex0.179.0, Claude2.1.355, OpenCode2.6.7, Pi1.11.0 and Antigravity1.6.2 each discovered the locally generated server (no explicit MCP config CLI injection), exposed its tools to a fixed loopback provider, executed config --harness pi --config-dir tool-preview --dry-run, returned the selected nested folder preview in the next provider request, and exited0 after the second fixed reply. Each passed with2 main requests/0 rejections. Dry-run created no preview directory. Claude Channels remained a separate configured key, disabled only in this non-Channels private fixture. Fixture-only native per-server/tool approvals/exposure were documented client settings; product config grants no consent. These observations are Linux ARM64 only; actual Mac host qualification is pending, not inferred from generated-entry SDK tests.

## Concrete compatibility correction

Antigravity1.6.2 rejected the advertised config-tool schema before any provider request: Go regexp rejects the NUL-exclusion pattern's Unicode escape (invalid escape sequence), despite Draft202012Validator accepting it. The equivalent hexadecimal escape is supported by both validators. Source1853c3d7 changes only that pattern; existing invalid-NUL refusal and all-tool schema/default regressions remain passing. Actual Antigravity subsequently exposed/called the tool and returned the dry-run result normally.

Early test recipe corrections were TEST issues, not product causes: Codex Responses uses a namespace plus config function; OpenCode's optional automatic title used an auxiliary request (explicit fixture title avoids it); Antigravity requires its native-added toolSummary argument. The Antigravity fixture approval belongs under permissions.allow, not a top-level allow. No product consent, native input, runtime guard or timeout was changed to accommodate these fixtures. The initial schema failure is distinct from those recipe errors.

## Current qualification and remaining work

Exact-source portable7037 PASS/27 native deselections (195.71s), branch5373/6304=85.2316%, Ruff372/format/requirements and native acceptance completeness PASS. A preceding full run's four failures were stale test assumptions: setup text position, Antigravity's pre-MCP file set, and Codex config byte equality. The corrected owning85 tests preserve the existing PTY/trust/hook oracles. Fresh offline distribution29/29 PASS;115 runtime files match final Git/wheel/sdist. No runtime change followed that build.

Existing maintained run_native controls qualified all five Linux MCP cases (one real config dry-run each, native exit0/2mock requests/0rejections); the final strict fixture parser adds malformed/foreign-path/noninteger negatives without a Native behavior change. Initial four-client maintained positives were reused; Codex's one focused normal rerun passed after the bounded correction below. Current tests label fixture approval as disposable owned project/profile scope rather than implying native user policy was changed.

The existing acceptance map now REQUIRES the MCP node per client while retaining all prior lifecycle nodes. Normal jobs select17 adapter nodes plus the unchanged global cycle; the focused Linux result is not a claim those full cohorts ran. Actual Mac MCP/normal CI proof remains required; manager dispatches existing prepared jobs/branch, no new workflow/job/PR or qualification-branch machinery. Task083 owns post-CI final docs;081 owns release gates. No Native freshness replay is requested.

## Maintained-route checkpoint and effort disposition

Sourcec5ceaec3 adds the maintained native control and required mcp_tools acceptance case to the existing map (all previous lifecycle nodes retained; no workflow change). Standard run_native inside isolation with PYTEST_ADDOPTS selecting test_project_local_tools qualified Claude/OpenCode/Pi/Antigravity, one PASS each. Confinement reports loopback connected/external IPv4,IPv6,DNS denied errno101. Codex itself completed the real MCP config call with structured exit0, but the stronger mock-result parser rejected its native string envelope: `Wall time: <duration> seconds` then `Output:` then the JSON result. The earlier prototype's bounded result-path check had passed; this maintained matcher is a TEST defect, not a product regression.

After three unsuccessful local matcher diagnostic iterations, the final failure-only existing provider request retained the exact envelope (synthetic fixture only; no owner data). Manager disposition authorized the prefix-specific parser correction, deterministic RED/GREEN/invalid-envelope controls and one affected Codex run; that run passed1/0 with actual tool-result0 and normal native exit0. Raw requests stay in temporary standard failure retention, not committed/copied here. A separate failure-export call signature mistake was corrected to use the existing bytes/default API and preserve the original AssertionError. No new hosted run or runtime fix was inferred. The disposition is complete; no remaining local investigation hold. Mac/normal CI remains unqualified until actual results.

## Whole-case report upload permission defect

CI51074517829 Linux upload EACCES is separately reproducible without any native client. The watchdog reuses private session.atomic_json(), whose mkstemp replacement is0600; container root writes the public reports bind while the host uploader uses another UID. In the existing isolated Linux Python image with networknone/capdropALL, root wrote baseline0644 and watchdog0600 into a disposable volume: UID65534 read baseline and got PermissionError for watchdog. Public-only chmod0644 restored access; volume removed. Runner correction0db85f91 leaves private atomic_json unchanged and retains watchdog exit/result/cleanup facts. All10 owning real-Python watchdog tests and Ruff/format pass. This is a TEST retention correction, not a cause or repair for Claude failures, AG/cycle timeouts, or full owned Native cleanup.
