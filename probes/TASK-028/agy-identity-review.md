# TASK-028 selected identity correction consultation

Reviewer: reviewer/1. Date: 2026-12-02.
Exact source: `e25a4e90543ec42be0498fb69c5f17765b22e97d`.
Compared with failed hosted source `d621db5d5734e5c473e49f214406f7581053f4d4`.

Qualified SOURCE/CONTROLS PASS. Both source omissions in
[the first hosted assessment](hosted-agy-review.md) are corrected. No concrete
source blocker found to manager's next bounded two-case hosted invocation.
This is a partial consultation, not TASK-028 or native macOS parity acceptance.

## Independent verification

An isolated archive of the exact works/ source passed **494 tests in 8.02s**.
From works/:

```
uv run --locked pytest --no-cov tests/unit/test_antigravity*.py tests/unit/test_native_isolation.py tests/unit/test_provisioning.py tests/unit/test_ci_release.py
uv run --locked python ../probes/TASK-028/check_agy_identity_selection.py
```

[Raw controls](agy-identity-review-controls.log), [scope/data facts](agy-identity-review.json).
Ruff check and format pass all five changed Python files. The reproduced data
control evaluates actual Linux/Mac selection declarations. With the already
verified Mac executable bytes and a modeled parent, native_parent accepts the
valid origin after one actual hash read. Wrong size refuses before hashing;
wrong hash and foreign UID refuse after the actual read. No client is executed.
Existing positive/intermediary and missing/deep/UID/home/wrong-size/hash controls
cover both sizes. The Actor constructor controls verify both OS observer pins
using a Python process/display stand-in, without a native or tmux launch.

Independent whole-module AST reversal confirms:

- native.py adds only Linux263738080 and Mac239817072 size constants.
- runtime.py changes only its size comparison to the selected constant; hash,
  ancestry, UID, cwd, HOME and all other logic remain identical.
- controller.py changes only the observer's existing pin_path selection and two
  passive registration_present/probe_observed failure booleans. No new probe call.

Only these three modules and their two unit files differ in works/; no workflow
change. Provider protocol, functional busy/fresh-Stop/input/context/history/loss,
request limits, normal cleanup and45s/60s bounds remain intact. Linux still selects
its original size/hash/pin. Existing real artifact identities and previously
consulted workflow/isolation setup remain qualified by their recorded scope.

## Result limits

The original run46866555877 remains FAILED2/2. These source/data controls close
the definite size/pin omissions; they do not prove the full old hosted runtime
cause chain or a successful new Mac run. Later hosted results still require
exact run/head/artifact verification. No new standalone preflight, framework or
blanket replay is required by this consultation.

Reviewer invoked zero native clients, user tools/profiles, paid inference,
hosted jobs, pushes, release builds, publication or account actions. No product
code edited. TASK-028 stays in work with developer/1 until whole parity evidence
and review-queue submission; TASK-016 stays held. Preserve prior failures and
review history, including the earlier source consultation's missed constants.
