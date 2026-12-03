# Keep Core diagnostics separate from the Native TUI in Mac test launches

Developer/1, TASK-028. Manager authorized minimum Mac fixture bootstrap after
the ordinary warning/menu counter, plus actual bounded composer-row retention.
Outer Core OS argv change is explicit and reviewed below. No product change,
new proposal gate or Native run. Prior remaining actual47220523200 stays NOT
ACCEPTEDf6d5a8c3/2 FAIL108.61s; Channelsc849 and four components remain accepted.

The complete failing menu retained the exact Core initialization warning where
the third expected option was absent. Source launch.py emits that warning via
commands.run's Python sys.stderr callback while its foreground Native child
continues running. This is a concrete source/content lead, not proof of the
original paint timing or why init remained unconfirmed.

[Ordinary warning counter](claude-launch-warning.json), reproduced from works
with `uv run --locked python ../probes/TASK-028/check_claude_launch_warning.py`:
ordinary Python parent/child, actual Claude View/Renderer, exact warning literal.
Child paints a complete generated menu and leaves its cursor on the third row;
parent emits the warning after that paint. Shared stderr replaces that row,
and the original strict parser refuses. Redirecting only the parent's Python
stderr OBJECT preserves the warning in a0600 private file and selected index2.
Both child stdin/stdout/stderr remain TTY; expected parent/group/cwd/environment
relations and normal parent/child exits hold. Zero Native/input calls. This
reproduces the interference mechanism without attributing prior hosted timing.

Do not use shell2> here: that would change inherited fd2. The Mac test launch
instead execs the SAME Python with-I/-B and an inline bootstrap. It opens the
per-phase disposable0600 file, enters contextlib.redirect_stderr, then calls
CPython's runpy._run_module_as_main('git_harness'), the designated __main__
namespace entry. File path is removed from sys.argv first. No dup2, new process,
environment edit or Native argument/profile change. The original OSfd2 remains
the TTY and the product's unchanged Popen(close_fds=True) keeps Native/helper
terminal inheritance; the extra file descriptor is not passed to them.

The OUTER Core physical command line changes from-m to-c bootstrap plus its
private path. Core application argv0/module origin/tail, __main__ namespace/
spec, flags, cwd, stdout and exit behavior remain equivalent. Native plan argv
and its existing13-argument helper/ownership guards remain byte-identical;
those guards inspect the Native helper, not the outer Core command line.
Original owner/launch proof/PID process groups,120x40 pane, sockets/attach,
budgets/deadlines/holds are unchanged. Linux launch remains the original-m.
Normal product CLI/warning behavior is unchanged. This fixture writes every
Core Python diagnostic to its private file rather than suppressing it; Native
stderr remains untouched. Native compatibility still requires actual assessment.

[Actual Core entry counter](claude-core-capture-entry.json), reproduced with
`uv run --locked python ../probes/TASK-028/check_claude_core_capture_entry.py`,
compares actual Core help and an ordinary invalid argument (not Native help).
Main argv0 and origin match the installed git_harness.__main__, tail/namespace/
spec/I-B flags/cwd/stdout/exit0-or2 are exact; stderr bytes remain in0600 file,
no wrapper process. A one-shot profile receipt is used ONLY in this counter to
inspect main entry, never in the proposed fixture bootstrap or a Native run.

The existing later cleanup comparison now includes EVERY row between nearest
known120-column upper border and the known lower border at row38 of a120x40
capture. Both borders included;2..16 lines/2048 UTF8 bytes, each120 characters/
512 bytes. Missing/invalid/oversize region is unavailable, never truncated.
Unknown input representations are retained; surrounding chat/config/other
screen rows are excluded. Footer remains separate. The existing cleanup
capture/query is reused; no new Native read or authority. Same shared validator
checks composer_region inside cli_later_snapshot at artifact AND stdout.
This remains later, separate fields/text reads after failure, not rejection,
atomic/stable input, proof of a chip, or permission to retry/Enter.

[Full pinned paste handler facts](claude-full-paste-handler.json) retain offsets/
hashes of the ENTIRE IM handler and EF/TK/row/guide helpers, never a Native source
snapshot or executable. It includes normalization, conditional empty-input mode
conversion, previous-paste expansion, EF CRLF/CR/LF counting, length/row-clamped
large-paste branch, AND else-branch DT/Wme/Fye/qme/B2 metadata paths before typed
insertion. Actual Native event PN, Kr, dependent helper results and branch were
not retained; do not equate the33-character/one-newline transport payload with
that event without evidence. Formula at40 rows gives2; a V7 example text has25
characters/end27 with a two-column prefix, not a unique explanation of cursor26.
Composer matcher/ownership/observation predicates stay unchanged. The next
actual's existing late body data can identify representation, without guessing.

Verification:

- `uv run --locked pytest`:4658 PASS,18 Native deselected,61 warnings,
  121.67s/90.95% coverage.13 new entry/capture/region regressions.
- Focused core-stderr/native-gate/full-content/text/stdout modules:123 PASS1.11s.
  Actual installed main stdout/stderr/exit/tail, no overwrite, deep phase roots,
  Mac bootstrap/Linux unchanged, unknown rows at both boundaries, absent borders,
  oversized/invalid regions and existing diagnostic behavior. All fake/ordinary;
  no inference or coding client launch.
- Ruff check/format4 changed/new Python files PASS; one import order auto-fixed.
  Acceptance map complete true/workflow lint exit0.
- [Five source controls](claude-core-capture-source.json), reproduced with
  `uv run --locked python ../probes/TASK-028/check_claude_core_capture_source.py`:
  whole controller AST restores by removing only bootstrap/helper/Mac wrapper;
  bootstrap statically only opens its file/redirects Python object/runs original
  module with original flags/tail. Whole projection restores by reverting only
  later region producer/validator. Entire runtime, all origin/Native-plan/helper
  guards, accepted Channels, other capsules, runner/remaining2 selector, workflow,
  specifications, input, deadlines and holds exact against3d1d84a1.
- Runtime unchanged; no rebuild/repeated distribution testing needed. Accepted
  a7108e0c/698b42e4/111 exact runtime files/29 distribution checks remain qualified.

Source/counter/equivalence review by original reviewer precedes manager actual.
Remaining2 only, Channelsc849/four components not replayed. Same TEN constants/
three pure helpers/eight fields/33 numeric/34 boolean/minima/3-case/4-frame/16KiB;
new composer_region is inside the already validated late snapshot object.
Future collector uses exact executed validator, never producer/fixture imports.
All old collectors FINALIZED. No Native/paid inference/extra dependency/owner
configuration, no actual/task/cycle acceptance, historical-cause attribution,
guard relaxation or uncertain-message retry. TASK-028 WORK/TASK-016 held/
full-Claude cycle gate/LICENSEfac6/owner-peer intact.
