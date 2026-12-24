# TASK-096: Claude Channels feasibility

Read-only source research by developer/1; no Native launch, send, API mutation, configuration/profile/history write or terminal-input experiment. Owner rejects geometry work and requires built-in Claude delivery through Channels. This is a proposed correction direction, not implementation authority or historical-cause proof.

## Why ordinary managed launch lacks a channel

`harnesses/claude/supervisor.py:133–134` builds only executable + `--session-id SID` or `--resume SID`. It never selects `--dangerously-load-development-channels server:git-harness`.

`configuration.py:77–103` installs the separate `git-harness` channel MCP entry. General tools use `git-harness-tools`; those are different servers. Installing either entry does not select channel delivery. Configuration guidance already tells direct native users to select the development channel and grant normal trust/MCP consent.

`channel_binding.py:35–73` recognizes explicit bounded opt-in in the native parent's actual argv. `channel_server.py:305–315` starts ingress ONLY when that predicate succeeds; `channel_wire.py:110–118` otherwise advertises no channel capability. This is a deterministic ordinary-launch omission, independently of any current owner session or screen state. Synthetic Python checks confirmed ordinary new/resume argv fails opt-in; adding the exact existing selection passes; selecting `git-harness-tools` does not substitute.

Registration still requires MCP initialization, an actual owned native parent, matching SID/cwd/profile, selected target and original generation receipt (`channel_binding.capture/publish/current`). Missing URL is therefore not synonymous with missing MCP configuration: disabled selection, unapproved/unloaded server, failed handshake, policy restrictions, failed native metadata or changed identity can all prevent usable publication. No current private failure is attributed to one of these without evidence.

## Smallest proposed correction

1. Have the managed Claude native argv select the existing `git-harness` development channel for both fresh and resumed runs, preserving executable, SID, environment, profile and original-receipt finalization. Keep selection before other native options, as existing setup guidance requires. Disclose the native development warning; do not answer it or edit trust/policy settings.
2. Preserve project discovery/configuration and the separate general-tools server. A channel that is configured but not approved/initialized/current is unavailable, never implicitly registered. Direct native startup retains its explicit opt-in recipe; restarting with correct setup is a user action, not an automatic retry.
3. Make built-in Claude probe/send independent of screen comparisons. `managed.probe` currently falls back from `channel.probe` into `observation.capture_visible`, while `ManagedAdapter.send` returns Unsupported when URL is absent. `delivery.py:120–127` can then invoke tmux for unavailable/unsupported results. The approved contract must remove BOTH avenues for built-in Claude, not merely change its error text. Future unsupported harness fallback is separate owner intent; no new fallback is needed here.
4. Preserve current owner/child/birth/cwd/profile/target checks, exact generation, serialized native send and no automatic retry. Missing channel should explain setup/restart; unavailable channel should explain that no current connection is verified. Busy remains deferred under the existing conservative idle-only ingress policy. Do not silently change that queuing contract during this correction.

## Native constraints and honest outcomes

Official documentation checked on 2026-12-24 says custom development channels require explicit session selection; project trust, project MCP consent and a development warning remain normal startup steps. Organization policy can prevent channel delivery even when MCP tools connect. The generated command cannot promise availability or override those decisions. [Channels reference](https://code.claude.com/docs/en/channels-reference), [Channels controls](https://code.claude.com/docs/en/channels#enterprise-controls).

The official reference explicitly says notifications are not acknowledged: transport completion is not processing, and events can be dropped when channel registration/policy disallows them. Existing `channel_server.Ingress.dispatch` writes `notifications/claude/channel` then returns uncertain; `channel.send` likewise never returns accepted. Thus Channels can be the actual delivery mechanism without inventing confirmed delivery. A correlated model reply tool would be a separate mechanism/scope decision, not a required workaround or a new success claim in this plan. [Notification contract](https://code.claude.com/docs/en/channels-reference#notification-format).

Suggested default outcomes: missing channel — “Message not sent: messaging is not enabled. Restart the agent with messaging enabled.” Unverified/disconnected before write — “Message not sent: the agent connection is unavailable.” Busy — “Message not sent: the agent is busy.” After a possible native write — “Delivery not confirmed. Check the conversation before retrying.” Details belong in existing verbose/JSON behavior; no adapter/transport jargon is necessary by default. Never label an uncertain notification “Message sent.”

## Proportional verification proposal

Owning controls should pin fresh/resume argv and unchanged environment/SID; absent opt-in must not publish channel authority; wrong server/SID/child/generation and denied/uninitialized states must refuse. A recording transport must prove Claude never reaches terminal capture/paste/Enter when channel is missing, busy, unavailable or fails after write. Keep exact notification content, one native attempt, lost-reply uncertainty and no retry. Preserve history codec branch/cursor guarantees, including old-cursor refusal when channel history changes interpretation; do not rewrite old history to enable messaging.

Then use existing isolated/mocked Claude Channels cases for actual approved startup, current publication and notification behavior, with fresh/resume representative coverage and explicit consent/policy limitations. No extra framework, renderer, geometry, global settings, protocol replacement or owner-profile test is supported. Pure source checks establish launch feasibility; they do not prove a particular organization's eligibility or actual current-session delivery.

Mind: NORM-001 and current runtime-identity recall reused; original receipt/publication is authority, MCP configuration alone is not. Capture: none; task-specific plan recorded here.
