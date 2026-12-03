# Fixed-loopback bind and incomplete generated-menu wait

Developer/1, TASK-028. Manager authorized the minimal unnecessary-lookup
correction after the ordinary counter, then authorized incomplete-menu waiting
after the real Renderer counter. No new proposal gate. Actual47206733910 stays
NOT ACCEPTEDcdfdca90/3 FAIL232.26s. Its complete chain proves outer pre-capture
Budget.remaining expiry, not the physical time consumer. No retry or Native run.

## Ingress: remove an unnecessary reverse lookup

Ingress previously inherited HTTPServer.server_bind. That method first uses
TCPServer.server_bind, then resolves the bound numeric host with getfqdn and
stores server_port. Our endpoint is fixed127.0.0.1 and already advertises only
that numeric host. Product code never needs a resolved server_name. The lookup
adds no required identity, URL, ownership, admission or HTTP behavior.

[Counter](check_claude_ingress_lookup.py), reproduced from works with
`uv run --locked python ../probes/TASK-028/check_claude_ingress_lookup.py`;
[closed results](claude-ingress-lookup.json): actual ordinary Ingress/serve
with a controlled resolver advancing the clock16s expires its unchanged15s
publication budget before capture; a resolver raising OSError fails construction.
The corrected actual Ingress reaches capture/publication with those same
resolver conditions because it never calls getfqdn. Same ready/total caps and
publication budget, no real delay or actual DNS query introduced in the counter.
Ready/capture/publication facts are ordinary test controls, not Native receipts.

Runtime correction is one import and a two-statement server_bind override:
call TCPServer.server_bind, then set server_name/server_port from the actual
bound address. Socket bind/listen/backlog/reuse/context/port/path/own-process
identity and HTTP handler remain unchanged. Real HTTP POST to the same path
still returns200/application-json/unavailable/Connection-close; worker joins
and context closes the socket. Unit regression forbids getfqdn. Baseline
counter uses the exact stdlib old binding method; corrected case is actual
Ingress. This proves unnecessary resolver dependence and its controlled
budget mechanism, not that hosted DNS took the previous time.

## Incomplete menu: wait for a fresh frame without accepting it

[Pinned source, existing composer observations and real Renderer counter](claude-paste-menu.json),
reproduced with `uv run --locked python ../probes/TASK-028/check_claude_paste_menu.py`.
The same generated header/first two labels/footer seen in failed artifacts can
occur in an ordinary partial repaint: erase only the selected third row of a
complete real Renderer frame, leaving header/two options/footer. The original
strict parser refuses it. Restore the third row and that unchanged parser
verifies selected index2. This is a fixture partial-render counter, not a claim
that the hosted frame was transient or that its third text has been recovered.

The test helper now returns without input for only that narrow incomplete
generated-menu family. Exact single git-harness header, known option rows at
most once, optional source-known wrapped disclaimer, known footer/blank lines;
selected row absent or exactly the known third option. Foreign/duplicate
headers, duplicate/malformed option rows, foreign text, unsupported prefixes or
wrong/unknown complete selection still refuse. Unsupported partial context
also refuses. No unrecognized text is treated as an option or input authority.

Both existing startup callers already loop and read fresh frames. They retain
their original startup/case deadline and cadence; neither deadline is reset or
extended. A permanent missing option times out without Enter/readiness. No new
frame read is hidden in the helper. The complete original parser, normalized
counts, full option/selection predicate and selected-index2 check are unchanged;
the option tuple is shared verbatim. No movement to another option, guessed
label, acceptance of a missing option, extra key or weaker receipt is added.

Real Renderer+actual startup caller controls: incomplete forever gives timeout
with seven fresh frames/zero synthetic input callbacks; partial-to-complete
gives four frames/one synthetic Enter callback after original selection
verification. Native ownership/readiness is explicitly stubbed in this ordinary
control, never used as product evidence. Foreign/duplicate-header/malformed
real Renderer frames refuse with zero callbacks. Unit tests cover BOTH actual
ordinary/imported classes and BOTH startup callers, permanent missing input,
same deadline, no premature keys, duplicates, unknown/changed prefixes, foreign
text, wrong/unknown selection and wrapped source disclaimer. Actual terminal
input calls in all Renderer controls are zero.

## MESSAGE: keep exact matcher pending actual evidence

Pinned data-only source SHAa6066492 verified/never executed. Fixed payload is33
characters/one newline. Source TK800 and newline condition greater than
max(0,min(rows-10,2)) give800/2 thresholds at40 rows; setup-guide link condition
is constant false in this build. Thus that source large-paste condition does
not select a chip for this fixed payload at the known40-row geometry. This is
conditional source analysis, not a retained post-paste Native frame or a proof
about every renderer branch. Existing retained exact Unicode/multiline
observations replay through the unchanged matcher. Current hosted post-paste
frame and precise safe(message) subpredicate are still unretained.
No composer/observation/foreground/metadata predicate is changed. A collapsed
paste label alone would not establish exact payload equality. Prior pump
counter/acceptance remains fixture evidence, not a hosted cause/fix claim.

## Verification and review boundary

- Final `uv run --locked pytest`:4622 PASS,18 Native deselected,61 warnings,
  119.39s/90.95% coverage.20 new tests versus acceptedb56c1dd7.
- Eight focused ingress/channel/budget/chain/partial/detail/text/proof modules:
  266 PASS3.50s. Before menu scope addition, Ingress-only full4603 PASS123.20s
  and95 focus2.83s; first menu correction check171 PASS0.70s. Initial new unit
  setup missed its ordinary output directory (1 FAIL/2 PASS), fixed before final
  verification. Long-line formatting corrected; literal-only test edits after
  final full collection have identical parsed strings, final focus/lint pass.
- Ruff check/format four changed/new product-test Python files PASS. Acceptance
  map complete true/workflow lint exit0; those paths/schema remain byte-identical.
- [Source controls](claude-ingress-source.json), reproduced with
  `uv run --locked python ../probes/TASK-028/check_claude_ingress_source.py`:
  whole runtime AST restores by removing only the override/import; whole
  controller AST restores by reverting only the incomplete wait/helper and
  verbatim shared tuple. Both caller loops/deadlines, complete parser/selection/
  actions and all other runtime/Native/capsule/report/workflow/spec files exact
  againstb56c1dd7. Helper uses existing raw frame, never cached diagnostic facts.
- Fresh uv build/[distribution](claude-ingress-bind-distribution.json): wheel
  a7108e0c0457438b7ed113d3c809ee8d54cdf5c4da6abe7758bdd579ee196bd0,
  sdist698b42e4d0e3dc2ebf7c236585dbc57f0992ee657a512291a14845afa7e21001;
  current111 runtime files exact in BOTH,29 isolated distribution checks PASS.
  Later fixture-only menu edits are excluded from sdist/wheel by existing build
  config; current runtime bytes rechecked against both. Historical artifacts
  preserved. No Native, paid inference, new dependency or owner configuration.

Original reviewer coherent source/counter assessment precedes manager ONEactual
selection.33 numeric/34 boolean/seven text fields,2048B chain tag/1MiB known
file/3 cases/4 error frames/16KiB and exact pure-validator collector contract
unchanged. All old collectors FINALIZED. No actual/task acceptance, time budget
increase or prior physical-cause attribution. TASK-028 WORK/TASK-016 held/shared
cycle gated; earlier failures/four components/LICENSEfac6/owner-peer preserved.
