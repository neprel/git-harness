# Startup publication wait and selective evidence correction (source only)

TASK-012. First actual case2c34751 remains FAILED, independently qualified9ecfbc8.
It ended at3.2738s before the init deadline. No claim that native init would later
succeed; no replay. First Core CLI check never ran (cli=[]), so no check stderr
exists in that bundle. The Core/native helper's exit code was not observed before
forced PTY cleanup. Controller stdout/stderr,14screens/network trace are retained;
missing selected Core/native metadata cannot be reconstructed after removal.

Manager authorizes only source/fakes correction before new exact coordination.
The controller now polls an unpublished registration ONLY while the existing Core
launch.json proves this pane's exact parent/birth, boot, harness, predecessor and
live direct launch child. Helper death, missing/unknown helper, malformed proof,
foreign parent/boot/predecessor and malformed registration are fatal. Cold startup
may wait for its exact dead predecessor while the new verified Core child lives.
Actual public probe and actual owner-to-pane ancestry/endpoints remain required;
no ProbeResult/NativeView/receipt is synthesized. Product interfaces/code unchanged.

Initialization/onboarding stays inside the existing15s product/init budget; empty
input polling still has its12s cap. Protocol remains85s, cleanup absolute90s and
at most5s from an earlier failure. Existing103s audit/115s exec/model2 limits do
not increase. Cleanup uses no per-PID waits and never signals a changed birth.

Selective read-only snapshots contain only the exact selected descriptor,
owners.json/launch.json, private captured home/sessions directory stat fields,
and known-PID session JSON plus observed PID birth agreement. Raw bytes are bounded
64KiB per file, base64/SHA/inode/UID/mode retained, noncanonical/symlink/nonregular
paths refused. Missing files are recorded as observations, not inactivity proof.
No directory/process census, credential/config/auth store read, new backend or
observation framework. Snapshot deadline0.5s stays inside existing phase budget;
incomplete/error capture makes the case fail. Cleanup snapshots and captures pane
text/dead status before signaling, with each command clipped to its remaining
budget. Unavailable output remains explicit, never reconstructed.

44 offline source/driver checks pass, including real Core missing-file exception,
live-helper pending, dead/unknown/foreign/malformed refusals, dead exact predecessor,
corrupt registration, actual Core death, raw selected metadata/auth exclusion and
symlink refusal. Earlier driver/source failures and first native failure remain.
No native execution or new execution authority accompanies this correction.

Additional pre-execution fixture guard: runtime-text helper PID/birth must already
be in the observed owned tree before view can track it. Valid offline regression
previously adopted an unobserved helper after an unknown probe; it now refuses.
45 offline checks pass. Native runtime proof/transport behavior unchanged; no
new actual case executed after first failure. Older27fa controller clearance is
superseded by this corrected exact source for future execution.

Final membership guard requires explicit PID membership as well as matching birth,
including a malformed null-birth regression (dict.get(None) must not admit it).
46 source/driver fakes pass. This remains a fixture cleanup boundary, no runtime
change or additional native action. Original27fa exact clearance was not executed.
