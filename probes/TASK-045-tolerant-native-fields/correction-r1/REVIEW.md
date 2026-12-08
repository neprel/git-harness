# TASK-045 R1 warning-boundary correction

Base source781d736336ad60bb11bde7aa4489960c2afd32b1/tested9982b29f.
Corrected source2e00a0a0e1bd47fcea6df7d763c2c59ed8038f13965ef6965aaff00da3ec738f,
patch9260ede8045eb831cd4807e077e6feb6c1d9b7681812fbaa0c03fb3676856825.
Exact10 paths: five existing product files and five existing test files. Original
docs/internal protocols/receipt identity/decoder result construction are unchanged.

Addresses reviewer-current/ASSESSMENT.md R1, the approved visibility requirement:

- Codex queue warns for additional queuedSubmission properties before the
  unchanged required identity/input echo checks; no second mutation or retry.
- Codex supports warning at both existing completed-item and response-item text
  block consumers without changing which message plane publishes events.
- Pi warns at the shared user/tool text-content reader and existing assistant
  text-block branch; no inspection of argument data or new type admission.
- OpenCode warns in its existing assistant text/reasoning block branch without
  changing text handling, private-state loss accounting or tool interpretation.
- Antigravity warns on fields of the already-known user-step payload19 (type14),
  including field255; existing wire parsing and known content are unchanged.

Product delta is15 inserted lines using existing adapter-local warning helpers.
No schema veto/registry/framework, tool-argument traversal, dependency, public
interface, field guessing or native execution. Existing known content/admission
continues succeeding, field values remain absent from diagnostics, and all
receipt/owner/prefix/no-op/uncertainty validations remain.

Unchanged independent repro script ../reviewer-current/test_warning_boundaries.py:
reviewer's exact base run5warning failures/2guard passes; current run7passes.
Its stdout/values controls, AdmissionUncertain/no retry and sealed-prefix controls
are unchanged. Current receipts ../correction-r1-reviewer.xml/.log; source.json
pins the unchanged repro script hash. Separate run399affected existing/reviewer
controls passed1.36s, ../correction-r1-focused.xml/.log. Existing unit positives
were strengthened for exact nested additions, both Codex message planes and
queue identity, and an Antigravity inner-payload/no-op/prefix positive/negative.

Full final changed-source regression/coverage/lint/native-selection/CI summary is
recorded here after completion; no old5240P snapshot substitutes for revised
bytes. Independent revised review then manager-coordinated fresh CI are still
required. Task remains work, no staging/source commit/push/native/dispatch yet.
Root LICENSE and upstream/raw prior findings remain unchanged.
