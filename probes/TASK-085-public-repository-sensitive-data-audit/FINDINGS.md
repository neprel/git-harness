# TASK-085 public-data audit

Read-only audit; no candidate values, raw transcripts, credential validation, owner-profile access, uploaded copies, new scanner, or destructive remediation. No confirmed exposure identified **so far**. Classification of remaining structured fields and access limits is still in progress; this is not a final clean verdict.

## Baseline and reachability

Public repository `neprel/git-harness`, default main `8d78540966e2e81f54a410a84a3c0bdf7585a33a`; product tree equals local `0d6db1fe18288f4efd5433022a1afacc3fec39f0`. Current intended cleanup is accepted TASK-084 `e57262292bc136eab5bbb3997fe11e0d447f03bd` atop `12f9c147b095a3d1b84d3e8ad92e6a82098b30cc`. Public history still contains files deleted locally; cleanup is not historical sanitization.

Actual public tips: main; tags v1.0.0–v1.0.6; four closed PR heads. Reachability from those twelve commit tips: 2,601 commits / 49,767 unique objects. GitHub Releases API returned no releases/assets; PyPI has seven versions, fourteen wheel/sdist files.

| Tag | Peeled commit |
|---|---|
| v1.0.0 | fb58d681d99ea7d0ae147cf4567ad5671873393c |
| v1.0.1 | e07c001b90036ef0188b34a3c12766fe67f6b094 |
| v1.0.2 | 17ad76368c5a0460e7fd9a6dab6a4101214813c1 |
| v1.0.3 | f65bb2851c394e9003033ec151877d1083e9955b |
| v1.0.4 | deec1e38df799989c770ddeb9c2dd48b64fd691f |
| v1.0.5 | d6840533a5cffcb925ac611bceb5b05f8c6a6b59 |
| v1.0.6 | bf266fdb8389692be6c15bb7e28dd250e1e31067 |

Closed PR heads 1–4: `9f54116a`, `a6463f9b`, `9bab10a7`, `fd335d31` (all full identities resolved locally). Bodies inspected through the provider API; no comments/reviews returned. No credential-shaped candidates in these four bodies.

## Completed inspection and classifications

- Existing Git grep/log checks: common private-key/provider-token shapes absent from current files, changed historical files, and commit messages across these tips. Sensitive auth/credentials/private-key filenames absent. These checks do not detect every possible opaque secret.
- All fourteen PyPI archives streamed in memory, SHA256 matched provider metadata, source/docs/resources matched their respective public tags. Zero unexplained source members, bundled profiles/history, or unsafe member paths. Generated distribution metadata is separate from source parity.
- Public 367 JSONL paths represent 305 unique blobs / 4,322 records. Forty-five distinct user texts reviewed by shape/provenance: controlled TASK prompts, native wrappers, committed codec fixtures, and native metadata continuation. Generated instruction/environment wrappers still receiving final provenance checks.
- Public 460 SQLite/database/sidecar paths: 126 unique main/WAL pairs inspected from disposable read-only copies, zero SQL read errors. Forty-six schemas identified. Credential-named nonempty columns were numeric token-usage counters; account/remote enrollment/memory/goal fields checked previously were empty. Forty thread-item JSON records and twenty FTS user/agent bodies carry controlled test markers. Remaining summary/encoded metadata fields require final classification.
- 9,371 JSON paths / 7,446 unique blobs inspected by structured credential-related fields. Human authorization prose and fixed fixture/status fields separated from credentials. Generic token fields in closed TASK-013 proof reports still need final endpoint-token provenance classification. Seven malformed/empty JSON-named fixtures are explicit format limits pending final shape/provenance checks.
- Across reachable history, 308 unique ZIP/wheel archives: 946 members; 933 member bytes already exist as plain public Git blobs. Thirteen archive-only members (83,704 bytes) had no common credential shapes or unclassified user-role record. No persistent archive copies created.
- Named JSONL/database history objects: 472; none historical-only outside current blob set. This does not cover arbitrary encoded data or unreachable/deleted provider objects.

## Public CI surfaces

Selected relevant runs: `51097438972`, `51089159972`, `51074517829` (current implementation); `50672888669` (final 1.0.6 CI), `50674099286` (build-only), `50674970278` (tag publication); `50239318238` (portable history), `50471441598` (ordinary TUI history integration).

Eleven selected original artifacts downloaded in memory: native aggregates from both platforms/history runs and both 1.0.6 distribution artifacts. Closed JSON checks found no credential fields, credential-shaped values, or user-role history records. Distribution archive byte-parity reconciliation remains to finish. No raw private Native trees appeared among the inspected aggregate artifacts.

Provider log ZIPs for seven selected runs contained 108 members / 4,008,180 bytes; common credential-shape checks returned no candidates. Latest `51097438972` attempt-2 log ZIP was empty: prior execution logs must be obtained through the attempt-1 route or remain an explicit access limit. Log-content context and opaque authorization checks remain bounded follow-up work; absence of a regex hit is not universal absence.

## Limits and remaining work

Finish structured-field provenance, encoded database content/fixture classification, generic opaque authorization context and distribution artifact parity. Record any unsupported binary/archive surfaces and inaccessible provider evidence explicitly. No private local/untracked owner material was imported to compare with public files. Full CI history is not exhaustively downloaded; selected material surfaces and actual retention limits are the claim.

Any confirmed exposure requires safe locator/class escalation and authorized remediation; current-file deletion alone cannot resolve historical/tag/artifact exposure. TASK-081 must recheck privacy deltas in subsequent docs, source and final artifacts before publication. Independent reviewer verdict is pending.

Mind: reused NORM-001, native-result-retention and public-native-report-permissions; no new reusable conclusion captured while classifications remain open.
