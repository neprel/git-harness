# TASK-018 all-five hosted source and finite execution preflight

Source-only, developer/1, original reviewer/1. No corrected Native execution.
This implements Stage B of ../native-hosted-plan.md, not a new test framework.
Current portable correction7ad1939c is independently accepted; its actual hosted
results are separate and still include failures. Whole018 remains OPEN.

## Selection and provisioning

selection.json records eleven unique Native nodes: Codex1/Claude2/OpenCode4/Pi1/
Antigravity2 plus exactly one global cycle. Default synthetic20 routes stay in
portable pytest. Claude busy_queue maps the existing DEFERRED3/no-extra-Main
Channels case under003R2/008R2, not queue admission. Its nested receiving/registration
maps the global cycle and is explicitly removed from per-client dispatch. No
nested Channels delivery claim or additional variant. Antigravity checkpoint4Main
and independently source-assessed delivery5Main/oneTUI/knownAux2 are separate nodes;
no retained sixMain replay. Existing native controller/model/protocol/ownership/
history/budget/normal-exit assertions remain, unchanged.

Data-only provisioning promotes existing TASK-015 combined Node22.19.0/four npm
locks, TASK-012 Claude ARM ELF metadata and TASK-014 Pi verified addon metadata.
Antigravity's exact existing TASK-026 official94,461,381byte archive URL/SHA and
sole263,738,080byte member are reused; existing pin.json verifies binary SHA before
chmod. No installer/client runs during network-enabled build. Pi client_files
only validates existing data. No version/dependency/pin/product runtime change.

Reuse reviewed Dockerfile.foundation and action SHAs/uv0.13.0. Existing native
fixtures require tmux/OpenSSL, now installed as existing test prerequisites along
with git/strace. Standard public ubuntu-24.04-arm, one20minute job, current installed
wheel, one combined manifest. Six sequential private Docker cases use explicit uv
entrypoint, --network none, loopbackDNS, no mounts,2CPU/2GiB/256PID, SYS_PTRACE and
NET_BIND_SERVICE, canonical private Claude hosts and audited descendants. No host
Native/DNS/trust/account action. Original per-case finite budgets stay unchanged.

Each exact reviewed exit/export/removal trap runs through a separate bash -e
process (not an if-tested shell subshell that disables errexit). Inner container
exit is checked; failed report mkdir/export does not bypass removal. All six
independent cases run even after one fails, aggregate exit fails; each export has
its own case filename. Only existing content-free summary JSON uploaded, no raw
private state/history/network traces. Actual inner exit/removal/absence is checked.
CI and build-only Release call the same workflow; Release build now depends on
native acceptance as well, so first owner manual artifacts require actual gates.
Existing publish identity/artifact/OIDC/firstmanual/laterTP policy is unchanged.

## Source controls and remaining boundary

78 portable controls PASS1.95s; Ruff/format299 and checksum-pinned actionlint PASS.
Six new archive controls refuse wrong name/link/extra/size/binary hash and verify
exclusive data extraction with synthetic verified bytes; no Native. Existing map
controls retain missing/version/wrong-group/outside refusal. Cycle selector is
checked separately from adapter dispatch.18Native nodes collect only; selection
is11required nodes, not execution of the other seven collected nodes.

Actual Python-only Docker orchestration controls use the existing named base
456eb1bab... with explicit Python entrypoint and no image/tag changes. All-six
child0 ->workflow0/sixexports; Claude-onlychild7 ->workflow1/sixexports/remaining
casescontinue; reports regularfile ->workflow1/noexports but all18totalcontainers
removed, prior inventories exactly restored. First local control metadata labeled
configuredClaude exit as synthetic exit for all cases; corrected control records
actual per-case exit explicitly before results retained. No Native/model execution.
These prove orchestration only, not native compatibility or hosted acceptance.

Original finite source preflight must assess the exact eleven-node selection,
existing fixed models/aux counts, budgets, currentwheel, confinement and cleanup
before any corrected Native/hosted execution. One actual hosted pass is still
required; references/collection/local controls are not substitutes. No blanket
replay of accepted local adapter proofs, new queue/nested variant, tag/upload/
account action, additional agent or root LICENSE change.

## Independent finite source preflight — reviewer/1

Qualified SOURCE/PREFLIGHT PASS at exact
`17dee8d6ee91e8b30d037288f2306b9b89c5ff0d`; whole TASK-018 remains open.
Reviewed isolated archive `/tmp/task018-review-native-17dee8d6/works`, complete
diff, existing controller scopes and approved busy/nested qualifications.

Independent [selection](review-selection.json) is exactly Codex1/Claude2/
OpenCode4/Pi1/Antigravity2 plus one global cycle:11 unique nodes per workflow
invocation. CI and build-only Release each call the same gate; this is not a
claim that the two workflow invocations share one physical execution. Claude
busy maps existing DEFERRED3/no additional Main, nested maps receiving/registration
in the global cycle, which is excluded from per-client dispatch. No queue-admission
or arbitrary nested Channels claim. Antigravity selects existing4Main checkpoint
and separate5Main/oneTUI/knownAux2 delivery; no sixMain replay. Other controllers,
fixed models/request ceilings, deadlines/history/owner/readback/normal-exit and
worker cleanup assertions are unchanged. Global cycle remains its full required
pass assertion, not an observation or the earlier qualified failed-r8 composition.

Provisioning is data-only: existing Node/four npm locks with --ignore-scripts,
Claude ARM ELF, prior exact Pi addon hash/ELF and existing Antigravity archive/
binary SHA and member size/name. Extraction does not invoke clients; malformed
archive and hash refusal controls pass. No product runtime, lock or client pin
delta. tmux/OpenSSL are existing test prerequisites. The new combined image
builds and installs its current wheel before offline execution; this review did
not build that new image or assert installed native compatibility.

Reviewed six sequential separate bash -e cases, explicit uv entrypoint, no mounts,
network none/loopback DNS/private Claude hosts,2CPU/2GiB/256PID/capability limits,
inner isolation checks and descendant syscall audit. Exit/report/cleanup failures
fail the aggregate while remaining cases run; mkdir failure cannot bypass removal.
Independent Python-only actual Docker controls reproduced all18 containers:
allchild0=>workflow0/six exports; Claudechild7=>workflow1/six exports; reports-file
=>workflow1/no exports. Every original container inventory restored exactly
([results](review-python-container-controls.json)). Existing named image unchanged;
no coding-agent executable, model call, new image build/tag or host Native run.

Independent53 provisioning/release/map/Claude controls0.28s plus25 Antigravity
controls2.13s PASS ([controls](review-controls.log), [Antigravity](review-agy-controls.log)).
Ruff check/format299 PASS; checksum-pinned actionlint1.7.12 exits0/no diagnostics
([log](review-actionlint.log)).18 Native nodes collect only ([collection](review-collection.log));
selection/map completeness is reference validation, not execution evidence.
Commands from isolated works/: locked pytest --no-cov on test_provisioning.py,
test_ci_release.py, test_claude_native_gate.py and test_antigravity_acceptance_protocol.py;
pytest --collect-only -q -o addopts= tests/native; python scripts/lint_workflows.py.
Python Docker control reused the submitted script in isolated probe paths.

Release build requires portable/foundation/identity/native acceptance; initial
manual1.0.0 then owner Trusted Publisher setup/later automatic tags policy remains.
No source blocker for the finite existing hosted gate. Native actual results,
corrected hosted portable residuals and whole-task acceptance remain open; no
blanket replay or automatic retry authorization is added. No push/publication/
account action or owner AGENTS/LICENSE edit. Original failure records preserved.
