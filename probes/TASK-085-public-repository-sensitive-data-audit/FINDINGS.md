# TASK-085 public-data audit

Read-only audit; no candidate values, raw transcripts, credential validation, owner-profile access, uploaded copies, new scanner, or destructive remediation. No confirmed owner credential, personal conversation or private-profile exposure identified in the audited surfaces. This is a bounded inspection submitted for independent review, not a universal absence claim. Public refs were reconfirmed unchanged at 2026-12-22T17:15:56Z.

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

Closed PR heads 1–4: `9f54116aa285fd106b9965880c5db9ddf311bfd2`, `a6463f9b0871ca5681d3ae60f5301778e6b5b90c`, `9bab10a70a6c87e62c6545a68e4a98d0b52a127b`, `fd335d3193a03c108df1995e26ad25998804a159`. Bodies inspected through the provider API; no comments/reviews returned. No credential-shaped candidates in these four bodies.

## Completed inspection and classifications

- Existing Git grep/log checks: common private-key/provider-token shapes absent from current files, changed historical files, and commit messages across these tips. Sensitive auth/credentials/private-key filenames absent. These checks do not detect every possible opaque secret.
- All fourteen PyPI archives streamed in memory, SHA256 matched provider metadata, source/docs/resources matched their respective public tags. Zero unexplained source members, bundled profiles/history, or unsafe member paths. Generated distribution metadata is separate from source parity.
- Public 367 JSONL paths represent 305 unique blobs / 4,322 records. Forty-five distinct user texts reviewed by shape/provenance: controlled TASK prompts, native wrappers, committed codec fixtures, and native metadata continuation. Environment wrappers use temporary test directories. The combined instruction/environment wrapper has five of six body lines matching public producer source and temporary cwd; remaining framing is native-generated metadata, not an owner-profile import.
- Public 460 SQLite/database/sidecar paths: 126 unique main/WAL pairs inspected from disposable read-only copies, zero SQL read errors. Forty-six schemas identified. Credential-named nonempty columns were numeric token-usage counters; account/remote enrollment/memory/goal fields checked previously were empty. Forty thread-item JSON records and twenty FTS user/agent bodies carry controlled test markers. The four distinct remaining summary/title/config-path labels match public producer literals. Existing Antigravity codec decoded 34 coherent SQLite backups into 108 events: all 46 user messages carry controlled test markers. SQLite WAL was paired before read-only backup; no protected/encrypted data was bypassed.
- 9,371 JSON paths / 7,446 unique blobs inspected by structured credential-related fields. Human authorization prose and fixed fixture/status fields separated from credentials. Generic fields resolved to 691 UUID activation/proof identifiers and 18 fixed negative-control tokens in TASK-013 (producer uses randomUUID and owned local proof endpoints), two mock API keys matching public source literals, two non-key status sentences, and four human permission narratives. Seven non-JSON-named fixtures: empty native config; deliberate malformed-index/source-literal negative; diagnostic review output; four Python-literal dictionaries containing only source/archive/controller/wrapper digest metadata. No candidate value is reproduced here.
- Across reachable history, 308 unique ZIP/wheel archives: 946 members; 933 member bytes already exist as plain public Git blobs. Thirteen archive-only members (83,704 bytes) had no common credential shapes or unclassified user-role record. No persistent archive copies created.
- Named JSONL/database history objects: 472; none historical-only outside current blob set. This does not cover arbitrary encoded data or unreachable/deleted provider objects.
- Supplementary historical JWT/Bearer/Basic syntax check found three changed commits / two files: `works/tests/unit/test_provisioning.py` in `10aa0e8d` deliberately supplies/asserts a fixed authorization fixture; `probes/TASK-012/owned-native-review/review.md:131` in `57de91dc`/`9ecfbc8f` is review prose, not an Authorization header or a decoded Basic user:password pair. No service credential was tested.
- Current local intended product/source/test/docs/scripts and probes also checked for common credential/JWT shapes. One broader short provider-key match is upstream `bun-types@1.4.2` documentation (`probes/TASK-013/bun-types-1.4.2/bun.d.ts:4095`); both local and public blob bytes equal the official npm archive. It is not owner-added content. The earlier stricter full-length provider patterns had no matches.
- Nine committed tar.gz paths match published PyPI file digests. Eight unique PNGs are bundled vendor skill icons / upstream npm documentation images, not captured owner UI. Other binary `.bin`/`.pb` records remain bounded by format/provenance and readable credential checks; no exhaustive OCR, arbitrary encoding decoding, or deleted-page forensic recovery is claimed.

## Existing-work locator clarification for independent review

All locators below are relative to public main `8d78540966e2e81f54a410a84a3c0bdf7585a33a`; no new retrieval or owner-profile comparison was used for this clarification.

- Permission narratives: `probes/TASK-057-portable-history-continuation/postpublish-clean-install-1.0.5/intent.json`, `progress.json`, `receipt.json` (each `authorization` field; 111 characters), and `probes/TASK-057-portable-history-continuation/reviewer-1/ci-50148134761/attempt2-WATCH-STATE.json` (`authorization`; 103 characters). Basis: release/observer operational authorization context; multiword owner/manager permission provenance, not a Bearer/Basic header, credential or native conversation record. This classifies those fields, not all surrounding prose or any private conversation by assumption.
- Combined native instruction/environment wrapper: `probes/TASK-011/owned-core-diagnostic-native/after-cleanup/native/sessions/2026/11/29/rollout-2026-11-29T08-34-08-01a22670-ae4f-7603-a944-44da649ca527.jsonl`. Basis from existing structured review: native user wrapper combines AGENTS instructions and environment context; temporary test cwd, six non-tag body lines, five exact public producer-source line matches. The user-wrapper text is 890 characters; the earlier 460-character classification concerned its instruction component. No private owner instructions/profile were loaded to compare.
- Other environment wrappers: `probes/TASK-011/native-api2/rollout-0.jsonl` (881 characters) and `probes/TASK-011/native-import-media/import-after.jsonl` (425 characters), both native environment context with temporary test cwd. Safe classification is generated environment/fixture context; no raw content is reproduced.

## Public CI surfaces

Selected relevant runs: `51097438972`, `51089159972`, `51074517829` (current implementation); `50672888669` (final 1.0.6 CI), `50674099286` (build-only), `50674970278` (tag publication); `50239318238` (portable history), `50471441598` (ordinary TUI history integration).

Eleven selected original artifacts downloaded in memory: native aggregates from both platforms/history runs and both 1.0.6 distribution artifacts. Closed JSON checks found no credential fields, credential-shaped values, or user-role history records. Both build-only and tag distribution artifacts match the published PyPI 1.0.6 wheel/sdist bytes exactly. No raw private Native trees appeared among the inspected aggregate artifacts.

Provider log ZIPs for seven selected runs contained 108 members / 4,008,180 bytes; common credential and supplemental JWT/Bearer/Basic checks returned no candidates. Latest `51097438972` default/attempt-2 ZIP was empty (runner acquisition failed); explicit attempt-1 endpoint recovered twelve execution-log members / 477,942 bytes, also without opaque authorization matches. Total inspected: 120 log members / 4,486,122 bytes. Log checks cover credential/authorization shapes and the controlled isolated-test provenance; they are not an exhaustive semantic review of every line or proof against every accidental model-output format. Absence of a regex hit is not universal absence.

## Limits and disposition

No confirmed exposure requiring rotation, public deletion or history remediation was found. No prevention/product change is justified by these classified false positives. No privacy exception or release gate is waived.

The scope is the actual public twelve-tip closure, current intended product/probes paths, seven published versions, four PRs, and the eight selected material CI runs above. Other historical CI runs/artifacts and any provider objects not reachable from the observed refs were not exhaustively downloaded. The deleted/missing Linux artifact in `51074517829` was never uploaded (recorded uploader EACCES); its original public logs were inspected, but no nonexistent raw private tree can be certified. Empty runner-acquisition logs do not prove test execution. No selected available artifact was expired; later retention expiry remains possible. GitHub Releases had no assets to inspect.

No private local/untracked owner material was imported for comparison; its existence does not make it public. Active TASK-080 evidence was preserved and local shape-checked, not automatically selected for publication. Intended source/probe deletions leave old public Git versions reachable. Ordinary public author identity, repository paths and synthetic temporary-test paths are not automatically private-data findings. Unknown encodings/forensic slack and arbitrary secret formats remain explicit detection limits, not clean certifications.

Any confirmed exposure requires safe locator/class escalation and authorized remediation; current-file deletion alone cannot resolve historical/tag/artifact exposure. TASK-081 must recheck privacy deltas in subsequent docs, source and final artifacts before publication. Independent reviewer verdict is pending.

Mind: reused NORM-001, native-result-retention and public-native-report-permissions; captured scoped reachability, WAL and provider-attempt lessons in `agents/developer/.notes/public-data-audit-boundaries.md` (no candidate values).
