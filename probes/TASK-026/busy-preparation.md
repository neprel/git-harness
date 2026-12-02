# Busy Unicode SEND and retained draft: preparation

## CURRENT R1 corrected source

Review ed0da81a correctly rejected the initial source; it was not executed.
Both findings are fixed with no framework, extra API, cap or policy change:

1. Native receipt content must equal request.message exactly, including Unicode
   and newline, as well as matching the recipient. Wrong/empty/non-string text
   remains UNCERTAIN with no retry. [Reproducible pinned source proof](send-receipt-proof.json)
   from inspect_send_receipt.py confirms strings.Join over remaining positional
   arguments with space delimiter, saved recipient/content pairs reused in the
   success SendMessageEvent; reflected RecipientId+8/Content+24 fields. One single
   argv message retains its internal whitespace. Go metadata names and sparse
   dataflow bytes are checked against the pin; no full function body copied and
   no Native executed. The old actual receipt remains shape-only, not retroactive
   proof of echo equality.
2. The local diagnostic draft predicate removes only the expected normal
   `esc to interrupt` hint before the existing idle-layout exclusions. It keeps
   the same header, consent/permission/cancel/modal refusal, exact current input,
   cursor, bracketed-paste, original owner and stable capture checks. No product
   safe-terminal policy changes. Regression exercises the real inherited
   predicate with busy hint and empty/exact draft, and rejects modal text,
   mismatch, duplicate composer or inactive paste mode.

79focused macOS and79private Linux ARM PASS (33history/20client/13receipt/13busy),
Ruff/check/format PASS. [New190input manifest](busy-r1-manifest.json) SHA
`572c39ad299471b6890bbeb739d9b750de837f5661f50e7bfa4b27ab8fa9aaee`;
[Linux ledger](busy-r1-preparation-linux.json) shows Native0/binary absent and
owned QA container removed/absence verified. Normal build plus exact source
bytes in wheel/sdist and direct wheel import PASS:
[package evidence](busy-r1-client-package.json),
wheel`eec7e75774398a2e52fa857dec3215fda88dce267e750c6a5a7c17fca1561d8d`,
sdist`969426307e05f55511fb868b7c69a7482ff858a71abb6a16c3a676cdb0a7c237`.
Artifacts /tmp/task026-busy-r1-client-dist/; corrected driver
/tmp/task026-busy-r1-execute.py uses that exact manifest and freshbusy-result.
Its source label will bind the correction commit. It must not execute before
original R1 PASS and revised manager finite binding. Prior fcec080b/efe30dbe
conditional never activated; earlier preparation and rejection remain below.
All native hold/draft/Main2/API1/negative2perturn4total/45-60-85/full audit/cleanup
limits and task-open qualifications are unchanged.

Prepared source only. Manager authorized preparation of this remaining native
queue/partial-input gate; no execution authority is inferred from preparation.
Original exact source review and manager finite binding precede the one run.

## Product change

Private `antigravity/delivery.py` translates the existing pinned native client
result to common DeliveryResult. A complete exit0/error-free `sendMessage`
receipt with exact recipientId and string content means ACCEPTED admission.
It does not mean inference/completed turn or establish current-ID ownership.
Any started call without that confirmation remains UNCERTAIN; no retry or
fallback is performed. A client that never starts is definite non-delivery.
Unsupported platform/changed expected owner refuses before invocation. The
caller retains current conversation/activation selection responsibility.
This is not registered, advertised or substituted for missing full adapter work.

## Exact finite proposed native case

- One ordinary Linux ARM1.5.20 TUI, existing private HOME/workspace and normal
  consent flow from reviewed SEND. No tmux, account or paid model endpoint.
- Normal verified SERVER/client CSRF startup configuration stays in memory;
  source pin/target process/open log/owned HTTP checks stay unchanged.
- Initial controlled USER is submitted once to the local fixed mock. Its first
  actual Main request is held for at most5s. The fixture records the hold and
  requires explicit release; timeout rejects. No fabricated busy status.
- While held, paste the unique fresh DRAFT into that TUI without Enter; verify
  exact composer row/cursor readback, stable capture, bracketed-paste mode and
  original PID/birth. This experiment does not expose safe_terminal capability.
- Start ONE private PRODUCT delivery with Unicode/multiline SECOND to the
  current hook-verified UUID. Require less than3s hold age before call, preserving
  the native client's1.5s budget inside the5s hold. Record whether the Main was
  still held when the API returned, then release it in finally. No API retry,
  metadata replay, replacement agent or response-positive auxiliary request.
- Main<=2, same known negative auxiliary<=2 per controlled marker/4total.
  Unknown routes, excess/ambiguous requests and any DRAFT in a provider request
  reject. Negative purpose remains unknown; earlier cap failures remain intact.
- Separate admission from completion. Completion requires receiving second fixed
  reply visible, same UUID/current Stop, four ordered controlled messages decoded
  from an actual SQLite backup by PRODUCT history.decode (including101), exact
  completed native-prefix cursor validation, and DRAFT retained in composer.
  Literal API-input rendering is not required. Unicode checks count decoded
  strings rather than JSON's escaped newline representation.
- Do not checkpoint/compare mutable first assistant rows as immutable. Capture
  the completed-prefix cursor before send and validate it on the final backup;
  the product validates all exact row values, not only transcript text.
- Same45s controller/60s audited child/85s driver,16MiB full network trace and
  2MiB controller file limits. Common positive loopback and external IPv4/IPv6/
  DNS-denial controls and complete unfiltered descendant network audit remain.
- Same pinned private image/--network none/DNS127.0.0.1/no mounts or exposed ports,
  CPU/memory/PID/capability limits. Copy source and exact native via regular tar
  entries. Export ONLY bounded evidence directory, remove owned container and
  verify absence. Forced exit is cleanup, not native End acceptance.
- Fresh `busy-result/` only; the old `send-result/` and raw failure predicates
  remain frozen. No retry, cap increase or detector-only rerun.

Controller: busy_probe.py; fixture: busy_fixture.py; history witness:
busy_history.py. Only exact known synthetic text is exported from the product
projection, alongside content-free native field/blob facts/hashes. Native raw
database/profile/log/auth values stay inside the removed capsule.

## Source and package checks

From works/:

```
uv run --locked pytest --no-cov -o addopts='' -q tests/unit/test_antigravity_history.py tests/unit/test_antigravity_native.py tests/unit/test_antigravity_delivery.py ../probes/TASK-026/test_busy_preparation.py
uv build --no-sources --out-dir /tmp/task026-busy-client-dist
```

76focused macOS PASS (33history/20native-client/11receipt/12busy preparation),
Ruff/check/format PASS. Tests include real held/released HTTP requests, exact
decoded Unicode uniqueness/caps, rejection of a leaked draft, actual controller
stand-ins verifying hold/draft/API ordering/release and separate capsule failures
for missing admission/history/UIreply/identity/hold/draft/prefix witnesses.
No Native execution. [Linux ledger](busy-preparation-linux.json) records same
focused checks/exact188inputs and container removal/absence. Manifest
[busy-manifest.json](busy-manifest.json) SHA
`efe30dbef930602a6ff82051815227f64c653d2c63d5125fa67a53538a59514f`.
The later hold-age correction changes test-only source, not product bytes.

Normal build and [package verification](busy-client-package.json) pass:
wheel`a59a3208eb209e10a4aa6474f4aff453ee8598ec0e727a6e8d8a3aeafaaadf91`,
sdist`48450a6c123dc77530039b350ac38b0d8576fa36df383654b4ae75145388c3fd`.
Four private modules match exact source in both artifacts; direct wheel import
verified; no tests/probes in wheel. No new dependency/license change/publish.

Native execution driver is prepared at `/tmp/task026-busy-execute.py` with the
exact manifest and fresh output guard, but source label remains unbound until
this checkpoint commit is created. It must not execute before original review
and manager exact finite authorization. Product setup, discovery/configuration,
current-ID after switches, busy behavior, lifecycle and history admission remain
unaccepted until their actual gates. TASK-026 incomplete/015held/018open.

## Independent preflight R1 findings — reviewer/1

Required corrections before fcec080b/efe30dbe execution. Independent76focused/
Ruff checks PASS;188hashes/all182incoming-codec bindings/package hashes+source/
exactwheel delivery import verified, QAcontainer independently absent. No Native
or product edits by reviewer. Existing checks miss two semantic cases below.

P2 receipt correlation: delivery.send accepts same recipient plus ANY string
content, including existing test receipt('native content') for a different
Unicode/multiline request. Developer's bounded pinned handler check confirms
sendMessage.content is echoed joined input, not fixed status text. Therefore a
mismatched content does not confirm this exact message and must remain UNCERTAIN,
not ACCEPTED. Require equality to request.message; add exact Unicode/empty/wrong-
content outcomes without retry. Retain bounded source facts for independent
reproduction. This follows approved exact-text admission semantics; no new request
challenge/API/protocol framework is requested.

P2 busy draft predicate: busy_probe.draft_composer delegates composer_candidate
which explicitly rejects 'esc to interrupt'. That is an idle-layout constraint
inside a test whose first Main is intentionally held busy. Independently invoked
actual predicate with exact empty > row/x2/paste mode/correct header and expected
busy interrupt hint: false. Existing controller fakes do not exercise this inherited
predicate, so the case can never reach draft/API on that busy layout. Permit the
normal interrupt hint locally for this controlled own-draft experiment while
retaining header/owner/exact-draft/stability/no actual modal confusion. Do not
relax product safe-terminal guards or require new per-key source archaeology.

Minimum focused fixes/source evidence/regressions/rebuild+exact new binding return
to original reviewer. No new framework, extra native call or cap change. Manager
conditional scope requires PASS without correction and is NOT activated. Work
remains with original developer/1; previous findings/raw evidence preserved.
026incomplete/015held/018open.

## Independent R1 corrected busy/delivery preflight accepted — reviewer/1

PASS5a5d0013/manifest572c39ad299471b6890bbeb739d9b750de837f5661f50e7bfa4b27ab8fa9aaee.
Both prior R1 findings preserved/resolved. Independent79focused/Ruff check-format
PASS.190hashes/all182incoming-codec bindings verified; preparation container
independently absent. Rebuilt wheel/sdist hashes/4module source bytes/directwheel
import PASS; reviewerNative0/no product edits.

Reproduced pinned receipt proof JSON from ELF as data: Go strings.Join target,
single-argv preservation, SendMessageEvent RTTI RecipientId+8/Content+24 and sparse
saved-pair success stores match. Exact request text now required alongside exact
recipient, with wrong/empty/nonstring content UNCERTAIN/no retry. Earlier actual
receipt shape alone remains insufficient for retroactive echo-equality proof.
This enforces existing exact-text semantics without a new challenge protocol.

Local draft predicate removes only normal interrupt hint before existing modal/
header checks. Real-predicate tests cover busyempty/exactdraft and refuse modal,
wrongtext/duplicatecomposer/pastemode failures. Product terminal guard unchanged.
Held first request max5s/age<3before1.5sAPI and explicit finallyrelease still ensure
busy overlap is evidence, not fabricated status. Product codec witness includes
actual101 content and completed-prefix validation; draft must remain unsubmitted
and present. SameUUID/reply/history/admission evidence stays separate. No native
UI literal-user-text requirement or mutable-assistant-prefix assumption returns.

SameoneTUI/API1/Main2/negative2perturn4total/45-60-85/full audit/cleanup; no caps or
infra changes. Manager revised conditional scope bindsexact5a5d0013/572c39ad for
ONE freshbusy-result after this PASS without extra acknowledgement. Oldfcec080b
is unauthorized. No requiredcorrection/retry/fulladapteracceptance; actual review
next/026incomplete/015held/018open.
