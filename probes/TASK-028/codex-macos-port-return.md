# TASK-028 coherent Codex port returned: isolated controller helper import

reviewer/1 returns exact2bb4e1cd partial coherent source to developer/1 for R1.
Do not dispatch actual native validation from this revision. No product edit or
native client was performed in review. Original TASK028 lifecycle stays developer
WORK, all prior findings/acceptances and originalreviewer identity preserved.

R1: tests/native/codex/controller.py imports tests.support.acceptance before any
bootstrap making the checkout test package available. Capsule invokes controller
as Python -I script from isolated workspace. -I excludes checkout/scriptdirectory
from sys.path; distribution contains product only, not tests. Exact immutable
source `uv run --locked python -I <controller.py>` exits1 with
ModuleNotFoundError: No module named 'tests', BEFORE confinement/environment/
manifest/native lookup. Existing native case therefore cannot start on eitherOS.
Portable AST-extraction unit tests and default full suite deselecting Native do
not exercise this top-level isolated-script import.

Independent source-root-only control in a new isolated interpreter imports the
same acceptance helper and observes runner1134 successfully. This confirms the
missing import location without changing controller/product source. Use the
existing test-helper bootstrap convention (Pi/Agy) or simplest equivalent that
retains installed-product resolution and mandatory resource identity. Add a
meaningful isolated import/startup regression with no native client lookup; it
must fail on2bb and reach the intended guard on corrected source. No weakening of
-I, installed-product checks, confinement, predicates, timers or budgets is needed.

Immutable archive /var/folders/_c/9qkspkfn7pl3m133nn9666g40000gn/T/task028-review-codex-macos-port-samigh2d.
Existing lint/format37 and freshbuild/full29distribution pass at finding time;
full portable suite continues independently. This blocker is not a hostedMac
native failure. AdjacentJSON stores exact isolated-process facts. Further review
controls/results will be appended without erasing R1 or prior qualifications.
Owner LICENSE/AGENTS/peer changes retained; TASK016held/no run/retry/push/dispatch.

Subsequent independent verification: full4008PASS/18NativeDeselected/60warnings/
90.64%branchcoverage123.92s, workflowlintPASS; originalR1 still blocked2bb. Corrected
240cdcc4 closesR1 through independently verified actual-I import/platformguard,
143focusedPASS8.82s; final coherent source review in codex-macos-port-review.md.
Originalfinding and source failure are preserved, not reclassified as a pass.
