# TASK-028 failed publication/readiness: source trace and concrete evidence gap

No runtime or fixture correction is demonstrated yet. Exact e4 actual evidence
45dd55b9/review aa357750 establishes three failed cases and the latest Channels
registration read unavailable with FileNotFoundError cause. It does not expose
why the Native/MCP publication path failed or the actual Mac composer rows.
No guard, input, query, timing, Native run or product source was changed here.

## Publication path before the unavailable registration

Owned ordinary/imported registration is **not** performed by the SessionStart
hook. `hooks.handle` accepts that event but only SessionEnd performs paired
cleanup. The owned `supervisor.run_owned` loop must first verify the actual
Native child metadata, its helper-parent/UID association and current tmux
endpoint, then call register and retain its original receipt. MetadataUnknown
retries inside the original15-second init budget; other caught association/
registration errors set failed and produce the existing startup warning. This
source path gives no authority to call init/register manually after timeout.

Direct Channels uses generated `.mcp.json` plus the guarded installed Python
helper. Its existing serve path requires the normal MCP handshake, then
`channel_binding.capture`: actual Native parent PID/birth/UID/cwd/opt-in/env,
native metadata, target selection and revalidation. Only then may publish
register the direct original owner. The configured development flag comes first
in the controller's existing argv and is accepted by opted_in; source inspection
found no demonstrated mismatch in that parser/configuration path. A runtime
MCP process, transport, parent metadata or publication error is still possible,
not proved by the final read_registration failure.

Both paths require `metadata.observe` before registration. That checks the
Native-published known-PID record, exact pin/version/kind/entrypoint/SID, OS
birth/domain/executable/cwd and stable private profile/file identity. Current
Mac static-source facts already verify C/UTC ps lstart and literal darwin; the
fixture inherited sandbox is allow-default except network, not a demonstrated
process-info denial. These source facts **do not establish** which operation
failed on the hosted Native process. There is no evidenced missing platform
branch, registration bypass, longer helper init budget or new UI input to apply.

## Composer counterexample against premature correction

In `Scenario.wait_empty`, composer_facts is recorded first. During startup,
`startup_pending()` then runs **before** `view()`/the public safe-terminal probe.
If a verified Core launch is pending, the loop continues without testing composer
readiness. Therefore even a perfectly matching empty composer can produce the
same line572 timeout while publication is pending. The retained empty-input
matcher itself still requires exact current geometry/text/cursor/footer; no
Mac empty-frame interpretation can be inferred from the scalar facts.

[Controlled reproduction](check_claude_readiness_order.py) executes the exact
existing wait_empty with controlled time and retained fixture text, no processes
or terminal input. With startup_pending=True, both the retained valid empty
frame and a deliberately changed prompt/lower-border frame time out **without
calling the probe**. With pending=False, only a positive available+safe_terminal
probe returns; an unsafe probe still times out. This explains why the actual
emptyPrompt=False/lowerBorder=False observations are not proof of pending user
text, a composer-parser defect or even a reached probe. It does not prove that
the real hosted ordinary case took the pending branch. Existing caller/owner/
current-frame/input guards are preserved. Ruff/format and repeated controls pass.

## Exact missing retained operation

The requested actual private evidence is **not available** in the completed
hosted artifact/log: the ZIP contains only macos-claude.json, and job stdout has
only its validated closed projection plus abbreviated pytest dictionaries.
The private paths are generated inside the now-finished hosted case:

- ordinary/imported: owned-controller.json (including startup_pending_error and
  views), owned-screens.jsonl (actual frame/geometry), owned-metadata.jsonl
  (already captured private directory/PID records), owned stdout/stderr;
- Channels: controller.json, last-frame.txt, terminal.bin and captured controller
  stdout/stderr/configuration. MCP helper-specific stderr is not separately
  exported by this fixture; its presence in any saved Native output is unknown.

The test's per-case TemporaryDirectory removes Native profile roots, and the
runner's existing private pytest-directory lifetime removes the saved outputs
after writing the current public summary. GitHub's runner is complete. Source
inspection or another API request cannot recover those discarded private files.
No actual Mac row, helper stderr or Native metadata value was reconstructed.

The **one missing operation** is a targeted projection of these *already-created*
failed-case snapshots into the existing bounded failure facts **before that
cleanup**, so the source-defined pending/probe branch, exact known composer-row
class and captured metadata/known helper warning can be distinguished. Keep it
at the current failure-summary boundary; no new Native read/query/process/input,
logger, artifact family or public raw frame/PID/path/credential export. Unknown
or unrecorded metadata/helper stderr must stay unavailable. This is a source
proposal for the concrete lost evidence, not permission for another generic
Native diagnostic loop. Manager must select its exact closed fields/source slice
before implementation or any further actual. Do not change registration or
composer behavior until the retained operation demonstrates a correction.
