---
id: TASK-034
title: Verify Channels startup readiness and retain actual check outcomes
role: developer
review_role: reviewer
developer: developer/1
reviewer: reviewer/1
priority: 1
specs: ["git-harness/FEATURE-002", "git-harness/FEATURE-003", "git-harness/FEATURE-008", "git-harness/FEATURE-011"]
depends_on: ["TASK-032"]
---

# Channels startup readiness and useful failure facts

## Source

Owner requests repeated full green CI. Firstcandidate47800092025/exact06d failed
MacnativeClaudeChannels beforetimer/message/model requests: channel_controller866
first core(check,--json) expected0; core457 observed nonzero. Its exact exit,
JSON and error code are already in the private cli record but omitted from the
closed public report. OtherMacnative11cases and all6portable jobs passed.

selected() verifies registration/owner identity, not live probe readiness. The
approved snapshot contract does not make init/selection a continuing availability
guarantee. Native metadata identity/idle matches; types_ok=false is NOT proof of
invalid metadata because missing procStart is allowed on Darwin under existing
guards. Do not invent a historical cause from that diagnostic.

## Acceptance criteria

- [ ] Examine the first-check assumption against the existing init/check
  contract. Demonstrate a legitimate controlled initial observation followed
  by readiness before changing behavior; historical exit/cause stays unknown.
- [ ] If justified, await verified idle readiness using existing read-only
  checks, preserving exact original target/agent/harness/SID/owner evidence.
  Validate result/status/JSON combinations, fail unexpected errors or identity
  changes, keep existing native-exit detection. No delay/deadline inflation,
  fabricated availability, message retry or adoption of a new owner.
- [ ] Project the bounded actual last CLI exit and relevant check/error enums
  from the existing private record into existing failure facts. No raw stdout,
  stderr, transcript, environment or new collection framework. Keep repeated
  readiness observations bounded rather than accumulating every poll forever.
- [ ] Verify meaningful initial/delayed-ready, malformed/error/changed-identity
  paths with existing isolated helpers and original independent review. No
  owner-local native clients, paid inference, speculative runtime/workflow or
  dependency changes, native matrix replay or new CI before manager selection.
- [ ] Preserve failedcandidate and Linux cancellation separately. If a readiness
  change is not justified, retain only the useful observation and report the
  concrete next step; do not force a green result.

## Execution

Assigned developer/1. Reuse reviewer cache
/tmp/task032-review-ci-47800092025/ and failedMaclog; no competing fetch.
TASK033 remains0/3, no repeat dispatch while this failure is investigated.

## Review

Assigned reviewer/1; review evidence and qualified causal limits independently.
