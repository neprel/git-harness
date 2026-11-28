# TASK-011 private terminal snapshot parser

Manager authorized an eligible private conservative parser using existing
ProbeRequest.expected_input and retained native source/captures; no public
safe_terminal/capability or mode change. Implementation is Codex-local terminal.py.
It performs no I/O or ownership lookup and returns VisibleInput orNone, not
ProbeResult. Adapter remains untouched and unsupported.

The parser checks canonical native SID and observed full Ready footer, coherent
plain/styled frame geometry, cursor visibility/position and simple single-line
composer layout. It distinguishes dim native placeholder from normal typed text,
checks exact post-paste input and source-compatible Unicode cell width, and
rejects unsupported controls/styles, unknown prompt/footer, nonempty mismatch,
truncated/hidden/inconsistent captures and unobserved input forms. It does not
attest a modal-free app, attachments, OS ownership or an activation lifetime;
matching visible text alone cannot authorize terminal input.

Native fixtures are byte-identical copies of the qualified native-footer-second
plain/styled captures, with provenance/SHA256 and original geometry. No new native
launch, inference, test dependency or configuration was used.

Initial focused run had88passes/2failures from the test expecting restored-width
capture to match row21. Actual retained restored capture's composer is row30,
while its separately obtained cursor metadata is row21. Plain/styled text agree;
the geometry/cursor tuple is inconsistent. The parser correctly refused it.
The test expectation is corrected to unknown, without changing native evidence or
loosening the parser. First log terminal-focused-first.txt remains. A subsequent
focused module check passes96tests with100% statement/branch coverage. Final combined197Codex checks pass; whole portable/package matrix below remains
qualified as private component verification, not full-task/native parser support.

Source basis: pinned ChatWidget PLACEHOLDER; composer render/input-enabled styles,
multiline hidden-row indicators and is_empty semantics; full statusline SID vs
truncated title; retained wide/draft/narrow/ended geometry. See
active-input-feasibility.md and native-footer-second-findings.md. Policy proposal
fresh-process-policy.md specifies unchanged defaults, no first-target predecessor
gate and unpaired-End automatic mutation refusal/manual cleanup fallback.

## Final component verification

Runtime/test18b19e1 adds only the private parser, regression tests and copied
native frames. Test-only78a915a explicitly closes the two existing SQLite fixture
connections while retaining transaction commits. Full first Mac3.13 run passed
1888 but emitted8ResourceWarnings; tracemalloc diagnostic identifies test helper
allocations at test_codex_storage.py96/258, not parser database use. The correction
passes197 combined Codex checks with tracing/warnings enabled and no warning.
Original full logs/diagnostic remain; no production storage behavior changed.

Final exact78a915a matrix:1888 macOS3.13 and1888 LinuxARM3.12.12 pass, each5 deliberate
native deselections; no warnings. Actual branch coverage85.3969%/85.5450%.96 focused
terminal checks cover100% module branches. Ruff/158format/workflowlint/build and
29 clean-distribution checks pass. Built wheel2da97555 has64runtime files matching
source byte-for-byte; sdist same, new private module imports from actual isolated
site-packages with matching hash. Package built at18b runtime remains byte-exact
after the test-only followup; no unnecessary rebuild or distribution repeat.

terminal-parser-verification.json links precise commits/platforms/coverage/package
hashes and limits. Every copied native frame matches original probe bytes; the
restored snapshot incoherence is kept as an actual unknown control. All executor
checks/portable containers ended; no native client/paid inference was used in this
component work. Original reviewer scoped source/component/policy assessment next.
