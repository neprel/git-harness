# TASK-027 r7 completed bounded observation

Manager authorized6a41759/manifestcc651460 for one ordinary explicit-opt-in TUI,
one MAIN/at most one TITLE and zero workers/timers. The pinned installed837f819
wheel ran inside the reviewed private Linux ARM capsule. This observation
completed; it is not whole-task, capability or automatic-finalizer acceptance.

## Actual delivery and busy refusal

[Controller/CLI evidence](observation-native-result-r7/controller.json) verifies
Native owner PID61/birth/SID, child142 endpoint and a plain Native PTY separate
from the output renderer, with no tmux delivery endpoint. Normal consent used
THIS server and one indexed development confirmation.

Core check reported idle/native available. The exact Unicode/newline/slash
payload with selected target as sender returned UNCERTAIN5: channel write is not
native admission. [One MAIN request](observation-native-result-r7/model-main.json)
then received the exact channel envelope. No terminal payload or fallback.
While that MAIN response was held, Core reported busy and returned DEFERRED3 for
the second message. No second MAIN or title was emitted. One fixed reply appeared,
Core returned to idle, and normal /exit completed with Native exit0.

[Capsule](observation-native-result-r7/capsule.json) records MAIN1/TITLE0, all
normal mock counts within their reviewed caps, no rejections. Two unrelated
CONNECTs received local503 with no forwarding. [Driver](observation-native-result-r7/driver.json)
records exit0/export0/container_removed=true. Forced fixture cleanup=false.
No extra Native/model invocation or scenario retry occurred.

## Empirical canonical-history defect

[Selected native rows](observation-native-result-r7/synthetic-transcript-rows.json)
contain one user row with isMeta:true, message role user and a string containing
the exact git-harness channel envelope, plus the fixed assistant reply. Cold
manual Core sync succeeded but added only one canonical assistant event. It
omitted the channel user row. Aggregate source losses include
claude.inactive_or_metadata_record1 and claude.native_metadata15; they do not
map an individual UUID to a reason or retain complete native ancestry. Native
JSONL hash was unchanged by sync.

This proves an actual channel user-history omission; do not promote all Native
metadata or invent a general isMeta interpretation. The observation checkpoint
contained no codec change. Subsequent repair work uses this transport-proven
shape and preserves the full-graph qualification. Manual sync is not automatic finalization.

## Actual shutdown order and limit

[Raw trace](observation-native-result-r7/observation.trace),
[hook records](observation-native-result-r7/hook-events.jsonl) and
[content-free ordering analysis](observation-r7-ordering.json) establish:

1. Native61 sends SIGINT to channel child142 at1796003094.097901.
2. Child142 receives it, then terminates by SIGINT at1796003094.135768.
3. SessionEnd observer217 enters at1796003094.574056407, exits at.575143451;
   both records verify channel child is already dead, with Native61 still parent.
4. Native61 exits0 at1796003094.653422.

No child stdin EOF is established. The original capsule normalizer only recognizes
SIGTERM/explicit EOF and thus lists child/parent exit; it is preserved unchanged.
The positive observation is SIGINT-before-SessionEnd, not an inferred EOF path.
MCP EOF/child death alone cannot authorize cleanup of a still-live parent.

Direct automatic finalization remains unimplemented. Next work is source-only
review of a narrow codec identification and existing receipt/verified SessionEnd
route after child death, without new store/common field/daemon or adopting a
replacement descriptor as the old owner's authority. No such product fix or
additional Native scope is implied here. All seven prior result bundles and
root owner LICENSE/AGENTS changes remain untouched. TASK-027 stays assigned and
incomplete for original review and coordinated remaining implementation.
