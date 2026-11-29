# Delivery and adapter architecture

## R1 - Adapter contract

Use a small explicit registry in harnesses/__init__.py. Define one common typed Harness protocol in harnesses/base.py. Each harness MUST implement this interface in its own package. Define typed requests, results and capability declarations in the common contract. The following method names and responsibilities are required; define concrete argument and result types in TASK-002.

| Method | Responsibility |
|---|---|
| discover | Discover the native session ID, launch target and live endpoints. Parse native hook input if applicable. |
| probe | Check native session identity, reachability and activity without launching a harness or invoking inference. |
| launch | Return native executable arguments, working directory and environment for a new or saved session. Do not launch in this method. |
| send | Submit a message and return a defined delivery result. |
| read_history | Read native history into the common portable event model. Return validated cursor, provenance and loss information. |
| write_history | Materialize portable events as a new native session. Return verified session ID, projection boundary and loss information. |
| configure | Plan and install native integration resources. Preserve unrelated user configuration. Support dry-run. |
| configure_options | Declare additional harness-specific CLI options where necessary. Return no options if none are needed. |

The typed LaunchRequest carries the canonical registration_path from the selected Target.path in addition to launch_directory, environment and optional session_id. Keep registration-path selection distinct from launch cwd and preserve the exact selected canonical file, including configured directory/filename overrides and aliases. Follow FEATURE-002 R1: one configured registration per target folder. This internal interface addition is owner-approved. The owning adapter may carry the exact selected file in one private child-startup value using existing LaunchPlan.environment. Consume it as an already selected canonical file, not as a directory prefix to complete again. It supplies selection, not ownership authority; retain existing known-path launch.json and native-owner checks where Core already applies them. Do not add a prepare-time predecessor requirement to a fresh empty target. Build a child environment copy, strip inherited adapter-owned selection through the existing identity_environment mechanism, and write the fresh value for this launch. Do not mutate the parent environment or add a public environment alias for --target. Ordinary native startup without a Core handoff retains configured DIR/FILE lookup; invalid/conflicting handoff must not silently register a default target. No new handoff file, registry, broker or public option is required.

Declare supported capabilities and tested version ranges. Implement each interface member or return the defined unsupported result. Do not guess missing capabilities. Keep native paths, environment variable discovery, API requests, hook payload parsing, native history formats and lifecycle resources inside the harness package. Keep common storage and synchronization direction in history.py, not in individual harnesses. Keep common delivery policy in delivery.py. Keep tmux in tmux.py as a shared fallback, not a harness. Do not use argparse or CLI exit codes in harness implementations. Use safe command arrays, bounded timeouts and strict input validation.

NativeSession may carry optional opaque history_context. The owning adapter
validates its native origin and captured read context; common code preserves it
without parsing native data. It is a history locator, not current-owner authority.
ReadHistoryRequest.dry_run defaults to false and conveys strict preview intent.
Propagate public sync/run preview intent through reads and recovery. Actual run's
internal canonical verification may explicitly permit scoped native reading while
keeping canonical storage read-only; this does not authorize import during that
verification. No START_BACKEND capability or adapter startup method is required.

Use package-relative resources (importlib.resources). Build hook configuration fragments as Python dictionaries in the owning adapter. Put TypeScript extensions/plugins and other executable native resources in their own harness package. Do not ship JSON hook or settings templates. Do not use a central harness template directory. A harness may split private native conversion or transport code into additional modules inside its package, but adapter.py implements the complete common interface.

Add a fake harness in tests. Prove that a new harness needs only its implementation package and registry entry for common operations. Harness-specific CLI options, if necessary, are registered through a harness-provided option declaration, not a conditional block in cli.py. Validate the public CLI behavior against FEATURE-001. No changes to watcher, timer, common history storage, delivery routing or CLI dispatch are permitted for a new harness.

## R2 - Message

Address the actual registered existing native TUI, not a replacement ACP or
headless conversation. Prefer its verified native delivery path; tmux is always
fallback after definite non-delivery and only when the safe submission contract
holds. Possible native admission followed by uncertainty forbids fallback/retry.
These rules apply to every harness and to user-launched configured TUIs as well
as optional Git Harness run workflows. Record unsupported attachment modes
explicitly; do not present a new agent as a successful existing-session attach.

Read one positional text argument or all stdin; reject empty input or ambiguous inputs. Preserve multiline text and Unicode. Resolve current harness only. Check ownership and liveness. Prefer native transport. Use tmux only after definite non-delivery and verified safe fallback. Do not fall back after uncertain acceptance. Return accepted, unavailable, unsupported, deferred or uncertain internally, and map to common exit codes (deferred: 3 with reason). No infinite retries or automatic resume. Do not interpret text as shell commands. For background triggers use the shared delivery function, not a new CLI process. Serialize deliveries to the same runtime as needed. Do not bypass permission prompts. If a transport cannot prove safe queuing or safe idle state, defer or fail rather than inject terminal input.

### Sender and reply routing

Accept optional `--from PATH` on the message command only. Resolve PATH with the same rules as `--target`, relative to the caller's working directory. Apply FEATURE-002 R1 smart completion of an omitted configured registration suffix, including for a missing candidate. Completion does not create the sender registration. Require a valid sender registration; do not require a live sender. Reject invalid sender targets before delivery. Use the absolute resolved registration file path as `from`. Send a JSON object with exactly two fields, `from` and `message`. Preserve the original message text in the `message` field, including Unicode and line breaks. Example:

```json
{
  "from": "/workspace/agents/platform-backend-developer/1/.harness/agent.json",
  "message": "The task is ready for review."
}
```

If `--from` is absent, send the original text without an envelope. The recipient can use the `from` value as `--target` to reply. Treat `from` as routing information, not authenticated identity. Do not send an automatic reply. Use the same envelope for all transports. Do not change watcher or timer event formats.

## R3 - tmux

Discover pane ID from TMUX_PANE and socket from the actual tmux server. Verify live session association using more than pane existence (process identity and trusted registration evidence). Verify again before delivery. Use literal text and safe submission; never send Enter to an approval prompt or arbitrary shell. A successful tmux paste MUST be followed by a separate Enter key sent to the same verified pane to submit the message. Pasting alone is not completed delivery. Before sending Enter, verify that the paste has completed, runtime ownership is unchanged, the prompt contains exactly the expected pasted text, and the harness is ready for safe submission. Do not send Enter immediately without this verification. If the post-paste state or Enter result is uncertain, return uncertain delivery (exit 5); do not report acceptance or automatically retry. Report terminal submission accepted only after the Enter operation succeeds; this does not prove inference or task completion. Do not claim busy or idle from pane existence. No tmux dependency if native delivery works. No implicit fallback to another harness. Test custom sockets, pane reuse, stale descriptors, multiline payloads and approval state.

## R4 - Output

Human output states target, selected transport and delivery result without logging full message content by default. A native queue acceptance is not evidence that the agent woke or processed it. Document version-specific wake/queue behavior. Report unsupported or uncertain paths explicitly.
