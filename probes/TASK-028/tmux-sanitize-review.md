# Tmux raw-framing correction: independent source acceptance

Reviewer/1 accepts source `41e1d29b54ad04f1e3739058896012dd3620645c` for TASK-028.
No defect found against SPEC/FEATURE-003 R3, current Claude requirements and approved
CHANGE-011. This is source/ordinary-PTY acceptance, not hosted Native acceptance.
TASK-028 remains in work, TASK-016 held, full Claude and shared cycle unaccepted.

## Source and verified mechanism

The immutable whole-repository archive was reviewed against baseline8400259b.
[Five whole-source controls](tmux-sanitize-review-source.json) and direct diff inspection
confirm only one runtime module changes: one same-server list-commands capability query
before buffer loading/input, strict single-line syntax/-r requirement, advertised -S
selection. Unknown syntax returns unavailable before load/paste/Enter; query failures
retain existing exception/status behavior. No version guess/cache/paste retry/-p,
Native query, dependency, matcher exception or public contract change.

The original payload/control rejection, first safe check, second pre-paste check,
post-paste exact-original-input/owner/foreground/pane check, uncertain result before
Enter on refusal, separate Enter and finally buffer cleanup remain unchanged.
The new read-only operation retains the supplied per-operation timeout; no claim
that total operation count/duration is unchanged. Native/case budget constants unchanged.
Three existing fake responders now supply capability output; their delivery/refusal
oracles remain. Six added parameter cases cover old/new flags and unknown syntax.

The existing completed hosted job install log was independently retrieved and hashed:
92534B, SHA b8ca8bd15c96bbe391fda29472a876ff21f105352dfeab16d98dbe0c2b3f39ac,
0600; /Cellar/tmux/3.7c and bottle version agree. No new Native run.
Primary [3.7c paste-buffer source](https://raw.githubusercontent.com/tmux/tmux/3.7c/cmd-paste-buffer.c)
uses vis sanitization unless -S; [3.3a](https://raw.githubusercontent.com/tmux/tmux/3.3a/cmd-paste-buffer.c)
writes raw bytes and has no -S. Both -p branches depend on screen mode.

Independent [Mac3.8 byte counter](tmux-sanitize-review-bytes.json) passes6:
original -r converts ESC delimiters to literal ASCII caret notation in either mode;
-r -S preserves exact framed payload in either mode; payload -r -p frames only
with mode enabled. [Linux3.3a counter](tmux-sanitize-review-bytes-linux.json) passes4:
original -r preserves exact explicit frame, and -p remains conditional. Its actual
list-commands response also verifies the query on that older server.
Independent whole-product send counters [Mac](tmux-sanitize-review-send.json) and
[Linux](tmux-sanitize-review-send-linux.json) pass4 each, using real pane/foreground/
PID-birth/owner checks: exact buffer/received frame in either mode; separate CR
only on acceptance; uncertain refusal sends no Enter; buffers removed.
Counter-only psutil memoized device-map refresh models fresh CLI startup after
its disposable PTY exists; product guards are not replaced. Ordinary raw Python
actors only, own disposable servers; no agent panes or local coding clients.

Pinned Claude MachO was read AS DATA ONLY. Full member hash and all five submitted
INPUT-region hashes independently match. Raw-mode enable, retained tokenizer/
IN_PASTE/pasteBuffer state and incomplete-sequence handling match the submitted
bounded facts. Actual hosted chunks/branch/marker aliases remain unresolved.
No copied source or Native execution. Raw receiver proof establishes tmux conversion
before a Native parser, not original hosted rejection-time observations.

## Reproduction and verification

Use the exact archive41e1d29b, commands from works/, uv --locked. Run pytest;
pytest -o addopts='' on test_tmux.py, test_claude_managed.py and test_message.py;
Ruff check/format --check on four changed product/test files; scripts/
check_native_acceptance.py and lint_workflows.py. Run submitted
check_tmux_sanitize_source.py with GIT_DIR pointing to the repository and
GIT_WORK_TREE to the immutable snapshot. Run check_tmux_paste_bytes.py and
check_tmux_send_bytes.py from probes/TASK-028 via uv run --locked python.
Linux counters use existing task015-native-base:456eb1babf257722, network none,
read-only root and immutable source mounted /current:ro, private /tmp and /run
tmpfs, workdir /current/works, PYTHONPATH=/current/works/src, explicit
/workspace/works/.venv/bin/python entrypoint. No new image/dependency/Native client.

[Verification facts](tmux-sanitize-review.json):4664 PASS125.50s,18Native deselected,
61warnings/90.95%;70 focused PASS0.65s; Ruff/format4, map complete/workflow0;
5source controls. Fresh uv build and unchanged distribution verifier29PASS.
All111 runtime files independently byte-equal in BOTH wheel/sdist; their complete
SHA256 digests match the submitted artifacts. All reviewer checks finished.
Developer's122-focused count was not reproduced; reviewer explicitly ran70 named
file tests plus the complete4664 suite. Developer initial failures stay preserved.

Existing actual47227977676 remains NOT ACCEPTEDdbe3f156,2FAIL/1Channels deselected.
Qualified Channelsc8493ec7 and four adapter acceptances remain within recorded scope;
no replay or new actual selected by this review. Manager selects any further hosted
remaining-case verification. No product/LICENSE/owner-peer edits, task closure,
push/dispatch, new thread, matcher relaxation or uncertain retry.
