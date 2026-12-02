# TASK-004 independent review, round 2

Reviewer reviewer/1, 2026-11-27. Result: accepted.
Exact corrected implementation: `9973bdba88cb2e5211b9e70f9d6d6e4cf6588491`.
Reviewed a fresh isolated git archive extraction at
`/tmp/git-harness-review-TASK-004-round2`; product commands ran from its `works/`.
TASK-003 is accepted in done/. Round 1 findings remain in review.md.

## Corrections verified

- Known registration/ownership verification errors after a paste attempt now
  return DeliveryStatus.UNCERTAIN, mapped to exit 5. No Enter/retry follows;
  buffer cleanup remains intact. The original reviewer reproduction independently
  returns uncertain with operations load-buffer, paste-buffer, delete-buffer.
  Pre-paste configuration errors retain exit 2. Catching GitHarnessError does
  not suppress unrelated programming exceptions.
- ProbeRequest.expected_input distinguishes the empty input before paste from
  the exact full message after paste. The documented safe_terminal attestation
  requires that exact content and an idle text prompt, excluding shell/approval
  or unrelated input. Stateful fake-prompt tests exercise the real shared verifier:
  the clean expected text reaches Enter once; malformed registration, unrelated
  input and approval transitions remain uncertain without Enter.
- Original evidence is retained in round1 files. No runtime dependency change,
  native capability assertion or root LICENSE change was introduced.

## Acceptance and independent verification

All TASK-004 acceptance criteria pass. The reviewed command/service preserves
Unicode/multiline text and identical sender envelopes through both transport
routes, validates senders before delivery without requiring sender liveness,
supports absolute reply targets from another working directory, routes only to
the selected harness, serializes ownership-guarded delivery and stops after
native accepted/deferred/uncertain outcomes. Fallback requires definite native
non-delivery plus verified foreground process, pane and prompt state. Shared
delivery and command code do not import concrete harness packages.

Python 3.13.0 on macOS, exact revision:

- `uv sync --locked --dev`: passed.
- `uv run --locked pytest -q`: 406 passed, no skips, one native deselection;
  97.80% combined coverage; 231/242 branches covered.
- `uv run --locked python /PATH/TO/probes/TASK-004/review-repro.py`: uncertain
  post-paste result, buffer cleanup and no Enter, as required.
- `uv run --locked ruff check src tests scripts`: passed.
- `uv run --locked ruff format --check src tests scripts`: 67 files formatted.
- `uv run --locked python scripts/lint_workflows.py`: passed.
- `uv build`: wheel and sdist built.
- `uv run --locked python scripts/verify_distribution.py`: 23 checks passed.
- Read-only local tmux 3.8 `list-commands` and installed man page confirm the
  buffer/paste/Enter argument syntax, -N server suppression and queried format
  names. No user pane input was sent or captured.

Acceptance covers shared delivery and mock transport behavior. Built-in native
adapters still return unsupported and do not attest safe_terminal. Real native
wake/queue/approval and migration gates remain with adapter tasks and TASK-018.
No native support, release or publication is approved. No product changes were
made during review; the owner root LICENSE modification remains untouched.
