# Third-party notices

The event/provenance structure, JSONL/private durable publication patterns and
neutral validation in `src/git_harness/history.py` adapt
`src/session_migrate/model.py`, `jsonl.py` and neutral parts of
`formats/common.py` from xhluca/session-migrate, revision
`fefb719088dc0157b16f071065daa30434a0b980`:
https://github.com/xhluca/session-migrate/tree/fefb719088dc0157b16f071065daa30434a0b980

Modifications: explicit canonical/source identity, typed allowed content,
cursor/projection values, strict deterministic versioned codecs, append-only
rotation, transaction recovery, and omission of raw reasoning/context/opaque payloads.
The native Codex codec in `src/git_harness/harnesses/codex/history.py` also
adapts `formats/codex.py` from the same revision. It uses typed portable content,
one canonical message plane per native history mode, validated prefix cursors
and completed tool pairs; it does not deduplicate messages by text or copy
private reasoning/runtime context. Its `storage.py` uses the same upstream
`jsonl.py` patterns for private, durable, exclusive fresh-file publication. The Claude storage module uses those same exclusive-publication patterns. The native Claude codec in
`src/git_harness/harnesses/claude/history.py` adapts `formats/claude.py` from the
same revision, with typed portable content, exact source identity, UUID graph
selection, completed tools and strict physical-prefix/branch validation. It
omits private reasoning and native runtime configuration. The OpenCode public transfer codec in
`src/git_harness/harnesses/opencode/history.py` adapts `formats/opencode.py` and
`formats/opencode_v2.py` from that revision. It uses typed portable content,
qualified inline tools, exact export-prefix cursors, explicit loss accounting
and no native database, private reasoning or runtime configuration. The license
for the adapted code follows.

`src/git_harness/harnesses/pi/history.py` adapts `formats/pi.py` and `jsonl.py`
from the same pinned revision. It uses typed portable content, an explicit
selected leaf, physical-prefix/lineage validation and completed tool linkage;
it excludes opaque native context and never performs native storage writes.

The private candidate codecs in `src/git_harness/harnesses/antigravity/history.py`,
`wire.py` and `selection.py` adapt `formats/antigravity.py` from that same revision. Changes:
captured 1.5.20 column layout, bounded protobuf decoding, typed user/assistant
text, exact native row-prefix cursors, explicit omission counters and bytes-only
candidate construction, current summary schema, fresh publication and selective
inactive-index/cache transactions preserving existing entries. Actual native
admission, Core writer integration, tool/image mapping and runtime capabilities
remain unverified; no upstream package is used at runtime. Isolated fixtures
include reconstructed schema/text and checked known synthetic Native-produced
reference data; no account, configuration or credentials are included.

Repository-only `tests/support/offline_provider.py`, native provisioning pin/path
choices and the synthetic fixtures also adapt reviewed session-migrate test
material at that revision. Their complete license is retained in
`tests/support/LICENSE.session-migrate`; these test artifacts are excluded from
both product distributions. Provider changes include strict bounded requests,
Messages query handling, scripted tool/error responses and removal of Gemini.

MIT License

Copyright (c) 2026 xhluca

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.


## OpenAI Codex native test protocol

The fixed title prompt and schema in `tests/native/codex/protocol.py` are adapted
from OpenAI Codex revision `360319d8dee62d87e2d59fc0c21805d79519cfed` under MIT.
Copyright and license are retained in `tests/native/codex/LICENSE.openai`.
The fixture protocol supplies deterministic local responses; no native runtime
code or model service is included by this test resource.

## Official MCP Python SDK

The runtime dependency `mcp` is the official Model Context Protocol Python SDK,
licensed under MIT: https://github.com/modelcontextprotocol/python-sdk/blob/main/LICENSE.
It and its required transitive packages are installed from the locked dependency
metadata; Git Harness does not vendor or copy their protocol implementation.
