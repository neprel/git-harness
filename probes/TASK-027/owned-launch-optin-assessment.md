# Owned launch development-channel selection — reviewer/1

Source-only assessment of current supervisor.py: run_owned builds native argv
with only --session-id/--resume and SID. Therefore MCP configuration alone cannot
enable Channels for that path. The exact native pin/official source already
identifies --dangerously-load-development-channels server:git-harness and requires
interactive native confirmation; that flag does not bypass policy/eligibility.

Within owner-required FEATURE008 Channels PRIMARY and manager's minimal product
scope, adding this native selection for a recognized installed managed MCP entry
is implementation wiring, not a new public interface or approval-requiring
requirement/architecture change. No additional owner decision is needed for this
bounded behavior. Do not add a public Core option/dependency, silently accept a
native prompt, change policy/auth settings or force rollout/cache values.

Select only the actual entry the native launch will load at its verified project
scope; use existing managed command identity/installed invocation validation.
Do not guess arbitrary ancestor discovery, trust a conflicting user-owned entry
or rewrite configuration during launch. Absent/unrecognized entry preserves the
accepted fallback-only owned argv; invalid/stale owned configuration follows its
normal explicit validation/reconfigure result. No --channels wildcard or unrelated
server selection is needed. Fresh and resume launches preserve exact SID/cwd/home/
registration handoff and original foreground-helper owner/finalizer receipt.

Portable argv tests can cover configured/unconfigured/conflicting/stale cases and
correct native entry selection without executing Claude. Document automatic
selection for configured Core run and explicit native opt-in for ordinary CLI.
No-opt-in ordinary child must not publish/use a channel as if selected; definite
no-attempt unavailability can retain safe tmux, while possible native write stays
UNCERTAIN/no retry. Opt-in is only selection, not positive rollout/eligibility or
admission. Native prompt/consent and actual compatibility still require separately
reviewed/scoped acceptance. No native/model execution authorized by this review.
