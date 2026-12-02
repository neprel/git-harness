# Configured send implementation R1/R2 — reviewer/1

Exact10ea5dac is NOT accepted yet. Two concrete defects independently reproduced;
original developer notified and correction stays with developer/1/same reviewer.
No Native/preflight PASS. Current-model runtime direction and historical model
constructor removal fit owner008413e2; these findings concern required delivery
confirmation/model validation, not a new interface or transport framework.

## R1 — false confirmed admission from incomplete HTTP body (P1)

Real local Python server returns valid catalog, then HTTP200/application-proto/
Content-Length1 for SEND and closes with zero body bytes. _unary reads with an
explicit maximum amount, which does not raise for this premature EOF, and returns
(True,b''). Full send_configured returns startedTrue/confirmedTrue. That is
not a complete empty unary confirmation; caller maps it to ACCEPTED.

Minimum correction: establish complete declared HTTP framing before using a
catalog or treating empty SEND response as confirmed. Truncated catalog prevents
actual SEND (definite unavailable); started SEND with incomplete/malformed reply
is uncertain/no retry. Add actual socket declared-nonzero/emptyEOF and partial
catalog regressions; preserve normal empty success and total deadline bounds.

## R2 — conflicting model/alias oneof accepted (P2)

Pinned ModelOrAlias descriptor at0x709f974 has model1 and alias2 in oneofindex0.
Catalog entry selected current ID with model777 followed by alias0 is accepted
by _catalog_config because alias0 is treated as absent. A protobuf consumer's
last oneof value is alias0, not the verified enum777; source must not silently
select that model. Reject alias presence/oneof conflict, including zero/default
alias, instead of allowing this fallback. Test both field orders/no SEND.

## Reproduction and baseline

From works/: uv run --locked python
../probes/TASK-026/review_configured_response.py. This loads EXACT Git10ea5dac
module separately, uses the existing isolated ownership stand-in fixture and
real Python loopback sockets, never executes the Native binary. It reproduces
both defects even after current code is corrected. Output observed:
truncated_send_falsely_confirmed=true/model_plus_alias_zero_accepted=true.
The standalone script and prior findings are preserved; no product edits.

Independent128focused product/probe tests PASS/1.57s but miss these cases.
Source otherwise retains current status/catalog matching, no proxy/redirect/
retry and shared budget/real slow-header-body tests. Corrected exact source/
regressions/package/source binding still needs independent re-review before
Native. FullTASK026/writer/current-launch receiving/lifecycle remains open.
ReviewerNative0.

## Exact final R1/R2 component and finite preflight verdict — reviewer/1

PASS product9a6f3baa/ad05b6e3/submission49ccb71c without required correction.
R1 closed: exact finite-length reads plus complete line/header/trailer guard
refuse premature EOF; real incomplete catalog prevents SEND, started incomplete
SEND remains uncertain. R2 closed: any alias presence, including0/both wire
orders, refuses before SEND. Normal empty CL0 and valid chunked+trailer positive
controls independently pass. Timed owned socket cleanup and one shared budget
remain; no proxy/redirect/retry or opaque/history model.

Independent139focused tests PASS/1.69s; original exact10ea5dac reproduction
still exposes both bugs, corrected source SHA
7fd31730641403b3b576d48e48b69177064f534643420e779ca70ac5f67c5e02
replay closes both. Ruff/format PASS261files.441full-QA and477case hashes match
current and exact49ccb71c; final wheel/sdist hashes/all106source bytes match,
extracted registry import/empty caps verified. Read2990Mac/Linux full and139
Linux source reports/29installed checks. Both final QA and preserved R0/R1a/
initial-preparation QA containers independently absent. Previous findings/raw
artifacts remain unchanged; passing older suites were insufficient as recorded.

PASS configured case49ccb71c/manifest
ed52244ae17998a86f89534e36221c0fdd4cbff8c0a2791ab4e52ba59c0451c6.
Source plan uses normal no-model A setup and ONE exact-owner read-only catalog
request, no empty-ID Core/writer authority. B is actual unique enabled non-alias
advertised distinct same-base native ID, no guessed alternate; missing alternate
fails before second launch. Original owner dead before bare version1/executor0
product insertion preserving Native index/cache. Current receiving launch B/Core/
status is verified before installed configured send and re-resolved product B.
Only Main1/context/reply/read4/originalprefix/currentparentfullyIdleStop/native
executorB can establish receiving success. No calibration/history model/default/
new public interface/liveDB overwrite. Incoming native user kind is observed,
not assumed external101. Old transport busy/draft proof is NOT transferred.

Manager527a81b9 binds this exact source/manifest; conditional activates ONE fresh
configured-result directly, same twoTUIs/one45/60/85s/full audit/resources/checked
synthetic files/owned cleanup/title1/discovery1. No extra ack or retry. Return
actual evidence to original reviewer. Native HTTP/catalog/changed-launch actual
behavior and fullTASK026/writer/recovery/reuse/lifecycle remain unaccepted until
required actual evidence. ReviewerNative0.
