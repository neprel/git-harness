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
