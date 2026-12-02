# TASK-028 Antigravity macOS source candidate — developer/1

Ready for exact-source review before ONE manager-coordinated hosted invocation.
This is a partial implementation candidate, not actual Mac client acceptance or
all-five parity. No native harness has been executed locally; no new hosted run
was dispatched by developer. TASK-016 release remains held.

## Existing functions and setup

The existing two Antigravity native cases remain the selected scenarios:
checkpoint/import/export/receiving context and delivery with watcher/timer/final
history. Their test AST is unchanged except the module description. The provider
protocol, fixed response/request budgets and controller predicates are unchanged.
The existing45s case/60s outer bound remain; no new timing requirement is added.

Only the actual macOS Intel binary1.5.20 is selected: verified archive SHA256
57f24d7068cf49f023759a3f930cd9aabc40e973b754d300d2a7191bbec1e13a,
239,817,072-byte Mach-O member SHA256
3fb6ce2be2e39af040edb59e80ad8e975e2d9a6eba7892f99741f5543bfdc86d.
[All static Intel artifact identities](verified-macos-artifacts.json) and the
[executable/pin manifest check](macos-agy-manifest-verification.json) are data
proofs, not execution. The initial GitHub transfer stopped at its existing120s
budget; [incomplete bytes facts](static-transfer-incomplete.json) are retained,
then a Range continuation verified the complete exact published digest. Other
already verified archives were reused. Official updater metadata now advertises
1.5.22; it is explicitly NOT selected. No pin upgrade occurred.

Existing provisioning adds the actual locked Mac Intel executable paths and the
Mac Antigravity pin/archive. Linux pin bytes and paths are retained. npm ci still
uses committed integrity locks, private HOME/cache and --ignore-scripts. No client
is executed by provisioning. Native tests continue to require the installed wheel
and verify its runtime bytes unchanged after execution.

Controller setup canonicalizes its private root before binding the actual launch
cwd: the Python OS control demonstrates /tmp's literal alias differs from the
kernel cwd, while resolve() matches. The exact cwd/owner predicate is retained.
A private renderer-tool symlink selects existing Homebrew/system tmux on Mac;
input/consent/rendering logic is unchanged. Linux setup does not use this branch.

## Existing confinement, appropriate observations

A real Python control found the previous Mac profile denied a private AF_UNIX
bind/connect, despite permitting TCP loopback. The minimum three local Unix socket
rules now permit required local IPC. [Current-profile OS proof](macos-unix-isolation-current.json)
shows Unix and TCP success and unchanged child IPv4/IPv6/DNS EPERM; Native0.
[Reproduction](check_macos_unix_isolation.py). This is local ARM64 OS evidence,
not hosted Intel native proof. The prior31 hosted preflight proved only TCP and
child IP/DNS denial; its scope is preserved.

Mac child execution reuses existing private Workspace/Processes cleanup after the
real inherited-policy denial check. Success and timeout controls prove cleanup,
including no client launch before denial and no fabricated trace file. Its capsule
reports os_confinement_passed and the actual denial facts. Linux _run_traced,
verify_audit and verify_isolation ASTs are unchanged; Linux still records real
syscalls and refuses attempted external destinations. No kernel-audit framework,
new dependency, transport, public interface or native test skip is introduced.

## Existing workflows and controls

The existing _native-acceptance.yml gains direct workflow_dispatch selecting only
one standard free macos-15-intel job and these two cases. Both workflow name and
event distinguish a direct call from reusable CI/manual-Release/tag callers;
the original Linux native job is otherwise deep-equal. The Mac job prepares data,
builds/reinstalls the current wheel and uses the existing runner's outer confinement
path, not --inside. It exports only bounded native counts/facts and OS/CPU identity.
No extra standalone preflight dispatch is required.

Manager-approved R8 supplement changes only the portable Mac runner label to
macos-15-intel. Exactly six Linux/macOS Python3.11/3.12/3.13 combinations, tests,
coverage/install criteria remain. Documentation names the configured runner.
Historical ARM runs/cancellations are unchanged; no all-architecture/paid matrix.

[484 affected controls](macos-agy-controls.log) PASS8.12s; Ruff/format12 files,
workflow lint and the original native map pass. [AST/scope/source hashes](macos-agy-source-controls.json)
reconstruct the old controller after only canonical-root/Mac-renderer setup and
the old native module after only Mac pin/platform selection. All functional guards
remain. No full local suite, client/image execution, push, dispatch, release tag,
publication or account change was performed. Original reviewer source assessment
and manager's exact hosted coordination follow; actual client outcomes remain open.
