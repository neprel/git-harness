# TASK050: no safe existing RPC capture point under current constraints

SOURCE-only, exact local5291b9bb/44070a11c02 and upstream rust-v0.177.4. No new subscription, implementation, tests, Native/inference, source/index/CI or owner action. Primary URLs/blob/SHA256 are metadata only in rpc-subscription-source-facts.json; consulted sources were read in memory and not saved/vendorized. Source remains frozen.

## Existing workspace connections are not the TUI subscription

The owned helper opens api.Client in launch.py276 `_wait_ready`, then uses owned.root for loaded-root metadata and registration. That with-scope ends306; the TUI lifetime wait starts307 OUTSIDE it. api.Client.__exit__ closes the socket. It is gone before the interactive model turns, quit and backend shutdown, so it is not a standing unread queue that could be drained at finish. Keeping it alive would change its lifetime, and its deadline is the finite creation/startup deadline, not an approved session lifetime budget.

The controller's startup `with runtime.connection(...)` likewise reads thread/loaded metadata and closes. runtime.connection owns a fresh api.Client per operation and validates the process/endpoint around the request. Probe/admission clients are similarly scoped; cold history reads use rollout files. Workspace api.Client's entire request set is initialize, config/read, thread/read(includeTurns=False), thread/loaded/list and thread/queue/add. It does not start/resume/subscribe. Native message_processor invokes thread_queue_processor.add(params) without a connection-id subscription path; the inspected add route queues input, not a listener. This is not an already-subscribed testclient hidden behind `_request`.

api.Client._request276-289 DOES discard unsolicited notifications while waiting for a matching response. Retaining that branch would save only messages actually delivered to that socket. It does not cause HookCompleted delivery or recover notifications after the socket was closed. A global startup notice can arrive there without making the connection a thread-event subscriber.

## Native delivery proof: initialized broadcast is not hook fan-out

Exact Native thread_state.rs647-656 `connection_initialized` inserts a live connection/capabilities only; it does not insert any thread subscription. ThreadReadParams (protocol/v2/thread.rs1873-1881) contains only threadId/includeTurns. thread_processor.thread_read1037-1056 calls read_thread_view and returns metadata/history, with no subscription call. thread_read_response_inner3301-3323 has no connection membership operation.

The Native thread listener (thread_lifecycle.rs588-635) obtains `subscribed_connection_ids(conversation_id)` and builds ThreadScopedOutgoingMessageSender for the event. bespoke_event_handling.rs1163-1181 translates HookStarted/Completed using THAT scoped sender. outgoing_message.rs274-283 drops an empty recipients list and otherwise sends to those connection IDs. It does not fall back to global broadcast. thread_state.rs696-702 obtains recipients from the thread's subscriptions map. Therefore the helper's initialized/global-broadcast participation does not receive the needed hook payload simply because it shares a backend with the TUI.

The source-proven subscriber on this controlled path is the existing Native TUI connection that starts/resumes the thread. It already receives HookCompleted.run and feeds ChatWidget.on_hook_completed. Its connection/decoder is internal to Native, not api.Client or a controller object that this workspace can drain. Reading another process's stream or inserting a proxy would not be an approved existing capture point. Current Native logging/transcript limitations are in RESUME-HOOK-SOURCE-FINDING.md; no payload logger toggle was established there.

## Supported methods do not provide a passive subscribe escape hatch

Exact exported common.rs request registry has thread/unsubscribe, start/resume and mutation APIs; no thread/subscribe or read-only listener method was found. includeTurns changes returned history, not membership, and rollout drops HookStarted/HookCompleted, so a later read cannot recover these live summaries. Do not invent subscribe flags/methods.

Native start attaches the requesting connection; loaded-thread resume also explicitly adds its connection (thread_lifecycle.rs1254-1256). Reusing resume as a supposedly harmless read would create a new subscription, contrary to this grant. It changes Native has-subscribers state used for idle unload and may involve resume/settings/replay behavior. Even where it does not issue model inference, it is not source-qualified as lifecycle-neutral. thread/guardianReview is another subscribing method, but protocol comments require a tool-call policy review with a separate Guardian conversation; it is not passive observation and cannot be used under the no-inference/no-lifecycle-change requirement.

## Decision boundary

There is no complete evidence-capture plan that both uses an ALREADY-subscribed workspace connection and preserves the existing hook/lifecycle behavior: the presumed workspace subscription does not exist, and the actual subscriber lives inside the unmodified Native TUI. Merely buffering `_request`, keeping `_wait_ready` alive, or draining after quit cannot fix that delivery boundary. No implementation or new CI is proposed on those assumptions.

Obtaining authenticated failed-run status/entries would require an explicitly approved change at Native's actual subscribed receive path, or a separately approved subscription whose lifecycle/delivery effects are qualified. Neither is authorized now; no new service/proxy/process, Native fork or subscriber is created/proposed as approved work. Stopping at this exact boundary per manager instruction. Whole-command exit and the Mac hook cause remain unknown; all12 command-runner CLOSE=completed and sticky main0 remain distinct observations.
