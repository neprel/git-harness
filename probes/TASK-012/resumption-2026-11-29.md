# TASK-012 resumption, 2026-11-29

Developer/1 resumed after TASK-011 acceptance cb2ca37 and specification sync347dfa7.
Native manager round trip confirmed current role path/thread. No native client
was invoked during resumption. Owner AGENTS.md and root LICENSE are unchanged.

Current public Claude adapter remains unsupported; private verified components
are history, storage and metadata at checkpoint3be4786. Existing native evidence
already establishes ordinary startup, clear, in-process resume and normal exit,
private history publication/cold resume, and native PID-file observations. Do not
repeat those experiments without a new objective.

## Remaining interface boundaries

- Native metadata returns the same PID/birth/name/startedAt/SID after A-B-A.
  It cannot authorize activation replacement or delayed End cleanup. Approved
  CHANGE-004 explicitly grants Claude no binding mechanism. Keep common guards.
- Current official Channels documentation still requires Anthropic authentication
  (claude.ai or Console key); documented development consent bypasses only the
  channel allowlist, not organization policy. Existing local gateway consent and
  mock API key do not establish this requirement. Do not fake credentials, policy
  or native trust. Native Channels delivery remains unverified.
- Official CLAUDE_ENV_FILE documentation describes variables for later shell
  tool commands, not an immutable token attached to subsequent lifecycle hooks.
  Do not treat its session path or an exported value as activation authority.
- FEATURE-008 R1 permits safe tmux fallback, but current Claude metadata idle
  is not proof of the foreground composer or its exact input. Existing captures
  may inform a narrow prompt check; they do not establish delivery acceptance.

Official references rechecked with the web tool on 2026-11-29:
https://code.claude.com/docs/en/channels (authentication prerequisite)
https://code.claude.com/docs/en/channels-reference (development consent scope)
https://code.claude.com/docs/en/hooks (CLAUDE_ENV_FILE purpose)
These current pages are not substituted for pinned2.1.295 observations.

Next source-only assessment: use existing terminal captures and shared tmux
contract to determine whether a conservative exact foreground prompt/input
check is possible. No native execution or public capability change is authorized
by this note. Report a concrete finite objective before any fresh native check.

## Concrete terminal observation fixture

`tmux-composer-controller.py` uses tmux capture-pane and cursor/geometry fields;
no terminal emulator/parser is added. `native-tmux-composer295.py` derives the
existing private gateway/recorder/audit fixture, embeds that controller, omits
version/help and initial prompt, and uses zero mock response steps. All valid
provider HTTP requests are recorded by method/path; the first POST sets a stop
marker. This is fail-on-observation, not a guarantee against native retries.
Only generated-workspace consent and the native /exit command get Enter. Unsent
ASCII and bracketed Unicode multiline probe text never get Enter. The finite
controller deadline is32s, outer audited root40s and Docker driver120s; one TUI,
six named snapshots, no source/capability changes or lifecycle replay.

Two source-policy fakes pass (`tmux-composer-source-tests.log`), checking private
socket use, unsent text, ordinary exit and first-POST abort/cleanup. Initial fake
execution failed because the routed Path test double omitted cwd; fixed the fake
and reran both tests. This did not execute any subprocess or native client.

Native0 prerequisite check used existing image43fafc9d with no mounts/network,
zero native invocations. External IPv4/IPv6/DNS denial passed, exact295 artifact
hash matched, but **tmux is absent**. The script stopped before its child-audit
step. `tmux-composer-native0/driver.json` records exit1 and container removal;
no native observation ran. Report this missing prerequisite before image changes.

Manager approved minimal test-only tmux OS provisioning. Signed-repository setup
completed successfully (three installs, zero upgrades); while it was running,
prepared the explicitly permitted offline reuse of authenticated TASK-011 exact
Debian artifacts. Both succeeded without native/tmux execution; all setup containers
removed. Selected offline image456eb1 has full before/after client+Node+manifest
hash equality, matching Debian OS/ARM architecture, and only the three expected
package changes. Separate apt imagea5264309 is unused, not failed. Original logs
retained. `tmux-offline-overlay.json` and preflight bind the selected image.

Second Native0 `tmux-composer-native0-ready` passes: /usr/bin/tmux available,
exact295 hash, captured positive child audit, all external denials, zero native
invocations, copy0 and rm0. Source fixture/embedded controller binding and two
policy fakes pass. Submit this frozen case to original reviewer; actual ONE native
observation still requires that preflight and manager's concrete coordination.

Source freeze7d50417 was not cleared. Self-review found unsafe reliance on Ctrl-C;
reviewer b36d523 independently reproduced residual probe Enter (R1) and identified
parent/controller result schema mismatch (R2). Successor conservatively checks
probe absence after clears/before Enter plus exact rendered /exit, consumes actual
native exit/forced cleanup fields, and observes known private native/server PID
birth cleanup. Nine policy/actual-parent-contract fakes pass. Intermediate fake
AST selector failure is retained in source-tests-r2.log; corrected final log passes.
Same image/Native0/six-state/zeroPOST/32-40-120 scope. No actual native execution.
