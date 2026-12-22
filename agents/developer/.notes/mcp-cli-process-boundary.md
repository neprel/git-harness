---
type: Lesson
title: Keep the MCP protocol and CLI process lifetimes separate
description: Official stdio framing does not isolate CLI globals, codecs or detached worker cleanup.
generated:
  by: developer/1
  at: "2026-12-22T12:52:16+00:00"
x-workspace-sources:
  - {task: TASK-079, revision: f20fb2733c4625da861528a3ef4f673d1afc0268, path: works/tests/unit/test_mcp_facade.py}
  - {task: TASK-079, revision: 90268cbc2d9ebb1a21679240d9d36f4a589d710c, path: works/src/git_harness/mcp_server.py}
  - {task: TASK-079, revision: 90268cbc2d9ebb1a21679240d9d36f4a589d710c, path: works/tests/integration/test_mcp_stdio.py}
  - {task: TASK-079, revision: 90268cbc2d9ebb1a21679240d9d36f4a589d710c, path: works/tests/unit/test_mcp_facade.py}
---

With official mcp2.4.0, reuse its modern/legacy stdio runner while executing existing CLI operations in separate installed Python children. Snapshot cwd/environment/default target once; pass message bytes through private stdin and keep RPC stdout exclusively protocol. Force child Python UTF-8 mode explicitly: isolated Python under a Darwin Latin-1 locale otherwise decodes valid UTF-8 message bytes incorrectly. This is a tested interpreter boundary, not a change to native-client environment or payload semantics.

Cancel only the captured live child identity/process group. Detached target workers and verified private tmux windows outlive MCP EOF; launching a window is not proof of eventual native completion. Test real literal argv, distinct owned windows, EOF survival and later normal exit rather than substituting mocked tmux success. In isolated Linux containers, retain the existing init/reaper: without it a detached worker can terminate yet remain unreaped, causing a verified stop to fail. TASK079 controls failed without init and passed with it; do not weaken worker guards to accommodate a broken container lifetime.

The SDK range and transport semantics remain subject to approved contracts and future compatibility verification. These controls use synthetic owned Python adapters, not coding-client or paid inference acceptance. Integrated native selection remains TASK081.

Argparse defaults need conversion to the advertised JSON Schema type, not just JSON serialization. A tuple default for a comma-separated string option must be rendered as CLI text; a repeatable optional ignore list may legitimately default to empty. Validate the complete schema plus each property default separately, because check_schema alone does not test default values against their property constraints. The TASK079 correction covers all ten tools and a call using those watcher defaults.
