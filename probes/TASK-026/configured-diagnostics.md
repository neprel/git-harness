# Configured setup diagnostics — developer/1

Actual9106f97d and original review33e7da78 prove only setup ValueError; the
exact lost reason/callsite cannot be reconstructed offline. No product fix or
claim that models/catalog were unavailable follows. Native was not repeated.

Small fixture-only correction: configured_initialize records normal setup,
original-owner, owned endpoint, catalog read, alternate selection and owner
recheck stages. On failure it retains the exception type, existing credential
value redaction + existing bounded line redaction, and at most eight basename/
function/line frames. No source lines, locals, raw catalog or auth body. The outer
controller retains the same bounded failure details instead of a generic reason.
Native forced-close and initialization failure behavior remain unchanged.

Offline macOS:11 focused helper tests PASS (including9 configured preparation
checks); Ruff and formatting of all3 changed Python files PASS. Reproduce from
works/ with uv run --locked pytest --no-cov -o addopts= followed by these files:
../probes/TASK-026/test_configured_preparation.py,
../probes/TASK-026/test_initialized_preparation.py,
../probes/TASK-026/test_installed_message.py.

Regressions exercise actual synthetic endpoint rejection and selected-model
catalog rejection, proving distinct saved stages/reasons/callsites; a fake failing
terminal proves failure report persistence and unconditional close. Credential
values are removed; locations include no locals/source text. Native executions0,
no product/source/package changes, no dependency or public interface changes.

This is diagnostics source submission only. Existing477-input case manifest is
historical and intentionally does not match these edits. Old scope is consumed;
no Native driver may be rerun. A proposed future case needs its own fresh output
path, exact source/manifest review and manager finite binding. Same model IDs,
import/model selection and request behaviors remain unaltered.

## Independent source-only verdict — reviewer/1

PASS exact018d153a for diagnostic changes only. Independently inspected stage
coverage, existing native environment-secret replacement then bounded line
redaction, eight basename/function/line frames with lookup_linesFalse and
capture_localsFalse, outer propagation and existing cleanup. No raw catalog/
credentials/locals/source lines or new recorder/framework. Distinct endpoint
and catalog rejection tests preserve useful static reasons and exact callsites.

Independent11offline tests PASS/0.13s; Ruff/format PASS3files. Git diff confirms
no works/product change. No full product rerun needed for this fixture-only
change. Actual9106f97d reason remains unrecoverable; no cause or model/default/
selection fix is inferred. Prior seven raw artifacts remain unchanged.

Historical477manifest intentionally mismatches; old scope consumed. This verdict
is NOT Native preflight/activation. Future fresh-output source/manifest and
manager finite binding require original review before any new run. Product
current catalog/changed-launch/receiving behavior remains unverified.
ReviewerNative0/fullTASK026/writer/recovery/lifecycleopen.
