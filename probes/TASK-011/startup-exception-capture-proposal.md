# Minimal startup-exception capture proposal

TASK-011. Prior full failure8fa/97ec has qualified failed-evidence acceptance
af2e61b. No raw bytes changed; exact caught private exception cannot be recovered
from generic stderr, empty native logs or payload-free syscall trace. No specific
product/native-readiness cause is established. Manager permits source/fake prep;
NO native execution is authorized by this proposal or new helper files.

Concrete source-only observer:startup-exception-observer.py. A disposable
installed-wheel venv may contain a fixture module plus one private .pth import
line, outside git_harness package files. Standard sys.settrace filters ONLY
exact installed codex/launch.py private main. It records an exception propagated
into that frame before the current catch prints generic text, plus bounded
exception type/message/source traceback stage. It does not replace source,
return values, guards, invoke native APIs or record normal calls. If the exact
failing stage is api.thread or owned.root, it captures only that public root
DTO's whitelisted identity/cwd/version/status/direct/loaded/ephemeral/parent/path
fields; no arbitrary locals, environment, auth stores, headers or full RPC data.
One record <=16KiB; reason/path strings<=512, traceback<=12stages, collections
<=16items. Write failure prints a fixture error and leaves original result
unchanged. The eventual diagnostic must fail its capture requirement if a
refusal occurs but export is missing; observation is never product authority.

Suggested fixture-only .pth line, with known installed purelib path:
import task011_startup_observer,sysconfig; task011_startup_observer.install('/evidence/startup-exceptions',sysconfig.get_path('purelib')+'/git_harness/harnesses/codex/launch.py')
The observer module is copied only into that new venv site-packages. All72
installed product bytes/origins and guard hashes must still equal frozen wheel.
No host Python/native installation or native configuration is modified.

Zero-native fake smoke PASS: synthetic private-main catches original ValueError
and returns5 unchanged, root/APIstage fields captured, unrelated secret locals/
other modules/successful calls not captured, broken export cannot replace
original product result. Test restores host trace in finally. No git_harness
imports/native/Docker used in this observer smoke. Long source-literal E501
excluded from Ruff; observer itself passes default lint. Smoke stderr contains
only the deliberate broken-export fixture message.

Proposed narrow NEXT objective, pending manager scope and originalreviewer exact
preflight: ONEordinaryCore startup view,0USERmessages,0provider requests;
30controller/40audit/60docker-exec (smaller than full). Same dba source/wheel6317,
885LinuxARM image/client/lock/node/foundation, fresh unmounted privateHOME/config/
state/work/env-i, local mock/audit/denial controls/known reject-only proxy.
No busy/send/queue/history/timer/resume/import/lateowner campaign. Do not run
full fixture again. No product settings/feature/guard/timeout/logging requirement
change. Original product startup15/stop5 unchanged.

Controller must handle helper disappearance as an observed startup/Core exit
without replacing it with secondary NoSuchProcess. Capture actual Core/helper
exit/refusal and the exact observer record. If startup succeeds, normal quit and
record 'not reproduced'; no exception means old failure stays unexplained, not
permission for a second launch. If startup refuses, retain Core5 as product
failure and report whether original exception/stage was captured; diagnostic
observation is not runtime acceptance. Root/SID/peer/FD/receipt protections stay
unchanged. No extra user/model turn is needed to capture a startup exception.

Before any native execution: freeze concrete one-view controller/capsule/driver,
bootstrap-check observer installed origin and source byte equality with0native
synthetic exception in separate healthcheck output; originalreviewer preflight.
Reuse mandatory known-Core/native finally exports and R1 driver evidencecopy
before removal, no authstores/headers/mounts. Preserve raw exception trace with
PTY/Core proofs/native state/audit, including failure/no-reproduction. ONE
conditional execution only after scope/preflight; return anyresult/no retry.
