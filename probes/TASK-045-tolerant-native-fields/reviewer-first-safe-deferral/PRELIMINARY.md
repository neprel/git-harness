# TASK-045 first-safe extension — preliminary reviewer inspection

Inspected the in-progress two-path working diff against head 4700d435, following manager's read-only request. No preliminary scope or contract blocker found. This is not a final-byte review or acceptance; full result, exact freeze and source commit remain required.

The controller changes only the RuntimeError classification conditional in message_when_ready: one fresh event must be exactly a dict with the four expected keys, same message argv, exit 3, empty stdout and one of two exact target/tmux/pre-input reason strings. The newly admitted reason is safe foreground pane is unverified, uniquely before any buffer load/paste/Enter in product TmuxTransport.send. The second-safe reason remains admitted. Every other outcome still rethrows; original identity/readiness/wait/accepted-0 behavior is unchanged. No product/default/workflow change appears in the inspected scope.

Existing test parameters now cover both exact reasons; new negative parameters retain uncertain 5, wrong transport, multiline and unknown reason refusal. New actual product-transport controls couple the fixture helper with initial / before-paste / after-paste safe-gate outcomes, plus a first-safe owner-change terminal control. The stand-ins do not identify the actual historical failed predicate. The reported 92 focused passes and running full suite are not treated as final independently verified evidence here.

Contract/source basis: ../hosted-review-48377027615/FIRST-SAFE-DISPOSITION.md. Historical predicate remains unproved; original evidence and prior approvals keep their scopes. Reviewer performed no source/index/Native/CI/push action.
