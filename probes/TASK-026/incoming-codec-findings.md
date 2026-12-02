# External native message101: private history reader

The private reader now maps `Step.system_message114.agent_message4.content4`
to a portable USER event. Pinned native SEND already established an external
input101 and receiving USER turn; this change resolves its embedded schema.
It does not claim the old329byte body was decoded: that body was retained only
as a hash. Actual controlled101 content decoding remains a future witness in a
remaining native gate, with no detector-only replay.

## Reproduction and evidence

From works/:

```
uv run --locked python ../probes/TASK-026/inspect_incoming_schema.py /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
uv run --locked pytest --no-cov -q -W ignore::ResourceWarning tests/unit/test_antigravity_history.py tests/unit/test_antigravity_native.py
```

[Descriptor facts](incoming-schema-proof.json) are extracted without executing
the pinned ELF. The SHAguard precedes parsing. Only selected names/numbers/types,
offsets/lengths and descriptor hashes are emitted. Root `Step`11640bytes confirms
field114; enum confirms101=`CORTEX_STEP_TYPE_SYSTEM_MESSAGE`. SystemMessage
field4 is AgentMessage; its content4 and bytes step_payload9 share oneof0.

SystemMessage.message1 is never portable USER text. System-only events and
unsupported embedded step payloads produce missing-text losses. System and
agent fields omitted from portable text are counted separately; sender/native
IDs/render/media/source metadata are not silently flattened. Duplicate content,
wrong wire types, content plus step_payload and invalid UTF8 fail with conflict.
Native index provenance and full exact row prefix hashing stay unchanged.

Reader cursor format is now v2: v1 could already checkpoint101 as unsupported;
rejecting those cursors prevents silent continuation with a lost external input.
This private format is not a public capability or migration claim.

53 focused checks pass on macOS and private Linux ARM (33history/20client).
The first focused command accidentally used the global coverage default:
33 functional cases passed but aggregate coverage10% failed85%; the explicit
focused --no-cov command then passed. Existing SQLite ResourceWarnings in
codec/test helpers were observed; warnings are suppressed only in the focused
display command, not treated as runtime verification. No full-suite claim.
Ruff/check/format pass. [Linux ledger](incoming-codec-linux.json) binds
[182 source inputs](incoming-codec-manifest.json); native binary absent, no
native execution, disposable container removed and absence verified.

Normal `uv build --no-sources` passes. [Package evidence](incoming-codec-package.json)
records exact wheel/sdist bytes versus source and import from extracted wheel,
with no tests/probes in wheel. Artifacts: /tmp/task026-incoming-codec-dist/.
MIT wire/codec attribution remains in source and THIRD_PARTY_NOTICES.md.

## Scope still open

This is a source component checkpoint, not task submission/acceptance. No
adapter registration, public capabilities, native import/resume, busy/partial,
switch/exit or Core integration is claimed. Earlier SEND wholeprobeFAIL,
auxiliary refusal/forced exit and actual reviewer qualification remain intact.
No current Native scope or retry. TASK-026 remains assigned; TASK-015 held and
TASK-018 open. Owner root LICENSE/AGENTS edits are untouched.

## Independent private-code checkpoint review — reviewer/1

Qualified4f047177 accepted as source/component checkpoint, not whole TASK-026.
Independent53focused tests/Ruff check-format PASS. Reproduced hashguarded pinned
ELF descriptor extraction: exact selected names/numbers/types/oneof/hash JSON
matches incoming-schema-proof.json. Step114/SystemMessage.agent4/AgentMessage.
content4 and101 enum evidence is source-bound. ReviewerNative0/no product edits.

Verified all182manifestinputs, SHA07c7eb4c44563f166c04c83f38542d4c68ac2f459641c203c663826180bbcc34;
178prior bindings unchanged, only known history/test revisions plus2newsource
facts. Linux preparation container independently absent. Exact package hashes/
wheel source bytes and direct wheel v2 import PASS; tests/probes excluded.

Reviewed distinction between SystemMessage.message and AgentMessage content,
USER/provenance mapping, content/step_payload oneof conflict, singular/wire/UTF8
refusal and explicit metadata/unsupported-content losses. Existing full native
row-prefix hash remains authoritative. Private v1 cursor rejection prevents
silently carrying forward its101 omission; no public migration interface claim.

Reconstructed test fixtures prove these decoder mechanics, not contents of old
hash-only329byte native payload. Current actual SEND receipt/idlewake and original
prefix preservation stay independently qualified; direct current101 product
codec witness can be included in a remaining meaningful native gate, without a
detector-only rerun. Native writer/import/resume/Core/adapter/busy/lifecycle remain
open. No new Native scope/capability/task completion;026incomplete/015held/018open.
