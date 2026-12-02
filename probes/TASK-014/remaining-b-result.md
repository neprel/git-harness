# Remaining B execution result

The one authorized invocation failed before B launch. No native retry occurred.
Product source `2eda79b` and installed wheel `9f282fef5d6a2136de0fbdaab72d87f0d87ef07a1e65af7e34182f192d46aa69` are unchanged.

Evidence: [controller](remaining-b-native-result/controller.json), [outer driver](remaining-b-native-result/driver.json), [log](remaining-b-native-driver.log), [final index](remaining-b-native-result/project-final/selected/history/index.json).

Actual Core established the copied former owner ended. The Pi probe returned unavailable; exact saved-cursor cold read returned no events. The 1839-byte A transcript hash remained `5d6d6e60891b5f8f13abd52b00f7784c2559c7a2dbc3abd5ff8aec11bcb221be`. After preserving A, real Core sync restored fresh B `d8beda2d-5567-4ed0-bf49-7cff8504fea2` and repeated sync reused it with no change. These observations are not full native B acceptance.

The controller then incorrectly constructed B by replacing A's session ID and history context while retaining A's launch directory `/tmp/task014-installed/work`. B's actual Core checkpoint captures `/tmp/task014-installed/work/selected`. `read_context.decode` correctly rejected this mismatch before any B TUI launch. The driver must obtain B's own identity from actual Core selection/checkpoint; it must not modify stored contexts or weaken the origin guard. No product defect is established by this result.

Provider requests: 0; rejections: 0; launched views: 0; no timer. Partial evidence export exit 0; container removal confirmed. The authorization is consumed. A source-only driver correction and independent preflight must precede any newly authorized invocation. TASK-014 remains incomplete; TASK-018 remains open; capabilities remain unclaimed.

Reproduce the diagnosis without a native run: compare `controller.json` → `former.launch_directory` against the B entry's decoded `history_context.launch_directory` in final `history/index.json`, then inspect `remaining-b-controller.py` lines constructing `bare_b` and `read_context.decode` identity checks.
