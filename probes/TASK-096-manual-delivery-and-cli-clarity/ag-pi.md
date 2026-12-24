# TASK-096: AG inactivity and Pi admission

Read-only contribution by developer/1 against released 1.0.8 / qualified source `0b22fb707515f769b3c4f7117c021aa4f286fb2c`. No client launch, message, API call, interruption or owner-state write occurred. Private metadata was parsed in memory; no message bodies were read or retained. These are inspection-time observations, not a reconstructed failure timeline.

## Antigravity

`harnesses/antigravity/write.py:43–76` validates executable, canonical HOME, selected target, initialized profile and missing fresh import receipt before calling `runtime.require_inactive_profile`. Its broad preflight exception handler returns one generic inactivity reason for several conditions. That output does not identify the original failed subpredicate.

`runtime.py:474–531` checks selected known writers and then native processes sharing the destination HOME, including other workspaces. The preserved target currently has no AG binding or AG view. Read-only inspection found one running same-user process whose executable exactly equals the selected AG executable and whose HOME equals the destination HOME. No identifiers, environment values or private paths are retained here. This satisfies the active-profile refusal predicate now; an empty target registration does not establish profile inactivity. No permission error occurred in this inspection.

Classification: current refusal is an intentional profile-wide safety guard, not evidence of a broken import. The historical active/unknown/error subpredicate remains UNKNOWN because the original exception and process timeline are unavailable. “Unsupported” does not mean the client lacks import support.

Recovery: normally close sessions using that profile, then establish inactivity before a new switch attempt. Discovery performed neither action. Minimum feasible diagnostic improvement: distinguish observed active from unverified profile in bounded verbose diagnostics, retaining refusal and concise default guidance. No permissive fallback or automatic profile initialization is supported.

## Pi

`harnesses/pi/extension.ts:147–166` binds request owner/session/origin, invokes `sendUserMessage(..., {deliverAs: "followUp"})` once and returns `status="uncertain"`. Its source documents that the public API discards the asynchronous Promise; this handler neither awaits native acceptance nor correlates a resulting native message ID.

`protocol.py:92–169` correlates the integration challenge, exact owner, socket peer and endpoint identity. This identifies the integration response, not native admission. `managed.py:184–211` deliberately returns UNCERTAIN after either a successful exchange or a possible post-invocation transport failure. Common delivery must not retry or claim definite non-delivery.

Selected private state contains two retained Pi bindings. Both captured owners are positively ended and both socket endpoints are absent. Both selected native files exist with matching version-3 session headers. Only header fields were inspected, not conversation bodies. No surviving request-specific receipt reconstructs the reported send. The owner's visible-message observation is compatible with this implementation; “delivery not confirmed” does not contradict it or establish processing/completion.

Classification: expected conservative admission semantics under the current contract, not proof that the message failed to arrive. Historical exact invocation/acceptance remains unverified. An accepted outcome would require a supported native acceptance mechanism correlated to the exact request/session/owner, with rejection/lost-reply/branch-change controls. Echo, matching text, idle transition, socket reply or absence of an exception is insufficient. Such an enhancement is not established here. Minimum current correction is truthful wording: “Delivery not confirmed. Check the conversation before retrying.” Structured uncertainty and exit semantics remain.

## Independent controls and limits

A synthetic Python-only control replaced process enumeration with one fake native process and an empty temporary target: same profile refused as active; another profile allowed; denied environment inspection refused as unknown. These internal causes differ despite the shared preflight output.

A separate synthetic control replaced Pi exchange with a normal uncertain reply, then with a reply-lost ProtocolError after one invocation. Both returned UNCERTAIN and each invoked exactly once. No socket, native process or owner data was used. Existing owning regressions are `test_antigravity_integration.py::test_profile_inactivity_distinguishes_other_writers_from_unknown_ones` and `test_pi_managed.py::test_send_is_once_and_uncertain_even_on_success_or_transport_failure`; no Native replay was needed.

Imported AG native and Pi managed/protocol bytes matched the qualified source. No causal product repair is established. Future diagnostics should retain bounded actual failure classes without raw environment/message/profile data. Missing historical evidence does not justify guessed success or guard relaxation.

Mind: recalled NORM-001, mind protocol and shared saved-config/runtime-identity notes; ownerless locators are not inactivity authority. Capture: none; task-specific observations and existing admission semantics are recorded here.
