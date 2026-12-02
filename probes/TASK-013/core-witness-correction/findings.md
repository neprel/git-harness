# TASK-013 witness R1 correction

Product `51b352faf3fef5e368b0f50ffe6811e0e21874db` corrects reviewer
`6dd28dc` R1. The owned helper now uses the same positive endpoint check as
its external listener before returning current/revoked. Missing or replaced
endpoints return unknown, including for captured cleanup callbacks. No common
code, protocol, public capability or explicit manual stop behavior changes.

Run from `works/`:

```
bun ../probes/TASK-013/core-witness-correction/helper-loss.ts
uv run --locked pytest tests/unit/test_opencode_registration.py tests/unit/test_opencode_witness.py -q --no-cov
uv run --locked ruff check src tests scripts
```

Local Bun1.4.4 macOS ARM regression runs the complete product registration.ts
with only Solid's scheduler replaced by immediate fixture callbacks. The
synthetic helper exchanges actual authorize/enroll/verify frames through the
product helper loop; the product creates and validates a real Unix socket.
Current captured cleanup succeeds; unlink and ordinary-file replacement both
produce unknown and reject cleanup. All socket/temp files are removed. This
is an ordinary isolated regression, not native OpenCode or kernel-peer evidence.
The same regression against exact3ea7dcb source fails because cleanup does not
reject after unlink (`original-failure.log`, exit1). Corrected run exits0
(`helper.log`). Existing Python bridge/witness tests:8 pass; Ruff passes.

No native replay, inference, full-suite/build repetition or new native claim.
Earlier3ea7dcb/803527b evidence remains byte-for-byte qualified at that revision.
TASK-013 stays incomplete in work; smart-reference correction is separate.
