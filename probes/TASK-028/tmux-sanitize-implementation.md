# Preserve explicit bracketed-paste bytes across tmux versions

Developer/1, TASK-028. Manager authorized a minimum verified common transport
correction after actual47227977676 exposed literal caret framing. That actual
remains NOT ACCEPTEDdbe3f156/2FAIL105.33s. Channelsc8493ec7 and four other accepted
components stay preserved within their recorded scope; no Native replay.

The approved shared fallback must preserve the original payload and verify exact
editable input before a separate Enter (SPEC/FEATURE-001/003 and TASK-028,
CHANGE-011). This correction preserves that existing mechanism. It adds one
read-only tmux command-syntax query, not a Native query, public interface,
version/dependency requirement, new transport, matcher exception or retry.

## Established mechanism

[Existing hosted install log](tmux-hosted-install.json) proves tmux3.7c at the
failing Mac job; the private full log is0600,92534B/SHA
b8ca8bd15c96bbe391fda29472a876ff21f105352dfeab16d98dbe0c2b3f39ac.
Only closed version/offset/hash facts were exported. One attempted jobs/logs API
read failed; gh run view for the completed same job succeeded. No Native rerun.

[Primary upstream source facts/hashes](tmux-sanitize-upstream.json) show
[tmux3.7c paste-buffer](https://github.com/tmux/tmux/blob/3.7c/cmd-paste-buffer.c)
sanitizes stored data with vis by default; its -S branch writes raw data.
[tmux3.3a](https://github.com/tmux/tmux/blob/3.3a/cmd-paste-buffer.c) writes data
raw and has no -S. The upstream3.7 change log records the introduction. Both
versions condition automatic -p delimiters on the application's mode; the
existing reason for explicit framing remains valid. Older3.3a supports the
list-commands optional command argument, verified from its official manual.

[Byte counter](check_tmux_paste_bytes.py), with actual TmuxTransport._run for
load/save/paste, establishes exact stored buffer and received bytes at an ordinary
raw Python PTY. [Mac3.8 six cases](tmux-paste-bytes.json) reproduce literal
^[[200~/^[[201~ with original -r in BOTH bracket modes, before any Native parser.
-r -S preserves exact ESC delimiters in both modes. Payload-only -r -p frames
only when mode is on. [Linux3.3a four cases](tmux-paste-bytes-linux.json) preserve
the original explicit frame with -r in both modes, and confirm conditional -p.
Unsupported -S cases are not pasted on old tmux. No keys or Native calls in this
byte counter. tmux3.7c itself was not executed locally; exact hosted installed
version plus its upstream implementation and real3.8 reproduction establish the
transport conversion lead, without claiming original rejection-time observations.

[Pinned INPUT boundary facts](claude-input-parser-static.json) record offsets and
hashes from the same Intel MachO DATA ONLY. Raw-mode entry enables mode2004;
stdin feeds chunks into retained tokenizer/IN_PASTE/pasteBuffer state, with marker
aliases and incomplete escape handling before the main paste handler. Alias
constants/actual chunk boundaries/actual hosted branch remain unproven. This
source does not override the direct raw receiver evidence of tmux conversion.
No Native execution or source snapshot is retained.

## Minimum product change

After the original first safe owner/idle/pane verification, query the SAME server
with list-commands paste-buffer. Parse its single syntax line and require -r.
Add -S only if that server advertises it. Missing/unknown syntax returns the
existing unavailable/tmux-operation-failed result before loading or input.
No version guess, cache or attempted-paste retry. Every operation keeps its
original caller-supplied timeout. New query consumes one such bounded operation;
Native/startup/overall case budgets are unchanged.

Load exactly one existing ESC[200~ + original payload + ESC[201~ frame. Preserve
-r, no -p, all control-character rejection, the second pre-paste safe check,
post-paste original-input safe check, ownership/foreground/pane identity, uncertain
result and separate Enter/cleanup. Only the raw-preserving supported flag changes
paste behavior. Unknown/failing capability query performs no input. No matcher
stripping or acceptance of changed composer text.

[Actual send counter](check_tmux_send_bytes.py) runs the whole product send with
real _pane/_foreground/process birth/owner verification against only its own raw
Python actor. [Mac](tmux-send-bytes.json) and [Linux](tmux-send-bytes-linux.json)
each PASS4: both modes, exact stored/received frame, positive separate CR Enter,
post-paste refusal uncertain with no Enter, buffer cleanup. The long-lived counter
creates new PTYs after imports, so it refreshes psutil's memoized device map ONLY
in the counter to model a fresh CLI starting after recipient creation. No guard
function is replaced and product psutil behavior is unchanged. This is ordinary
byte/guard proof, not Native delivery or original rejection-time data.

Reproduce from works/: uv run --locked python ../probes/TASK-028/check_tmux_paste_bytes.py
and check_tmux_send_bytes.py. Linux uses existing task015-native-base:456eb1babf257722,
network none/read-only/private tmpfs, current source read-only at /current,
PYTHONPATH=/current/works/src, explicit /workspace/works/.venv/bin/python entrypoint.
All disposable servers/containers ended. No owner/agent pane or Native client.

## Verification

Five [whole-source AST controls](tmux-sanitize-source.json), reproduced with
check_tmux_sanitize_source.py, restore the entire previous tmux module by removing
only query/parse/flags and restoring the previous paste flag. All other runtime,
Native fixtures/helpers, Channels, runner/remaining selector/workflow/specs exact.
Unit cases cover old/new capability choice, unknown/missing/multiline/no-r syntax
with no input, and existing exact-input/refusal/timeout/no-retry guards.
Three pre-existing fake command responders now provide the new syntax response;
their actual delivery/refusal/config-error oracles are preserved.

[Final verification](tmux-sanitize-verification.json):4664 PASS128.08s/90.95%,
18 Native deselected/61 warnings;122 focused PASS1.36s; Ruff/format4files,
acceptance-map complete true/workflow lint0/five source controls PASS.
29 distribution checks/111 runtime files exact in both packages; hashes linked below.
No Linux full-suite or Native functional acceptance is claimed by the raw counters.
Initial whole suite4658PASS/6FAIL121.55s reflected those missing fake syntax
responses; corrected, never relabeled as a pass. Initial Ruff line-length/format
findings corrected. Initial Linux counter invocation inherited /bin/sh entrypoint,
then duplicate skipped-case names failed; explicit Python/unique names corrected.
Initial real-owner counter cached pre-existing device map and refused; counter
refresh described above corrected the fixture without changing product guards.
Initial distribution verifier found old0.1+current1.0 artifacts in shared dist;
original verifier then ran unchanged in isolated works with ONLY the two current
artifacts. Old artifacts preserved.29 checks and111 runtime files exact in both
wheel/sdist verified; [artifact hashes](tmux-sanitize-distribution.json).

Original reviewer must independently assess this coherent source/counter packet
before manager selects any remaining actual. No developer push/dispatch/Native,
uncertain retry, task close or full Claude/shared-cycle acceptance. Prior failed
actuals/source acceptances/Channels/four components/LICENSE/owner-peer preserved.
