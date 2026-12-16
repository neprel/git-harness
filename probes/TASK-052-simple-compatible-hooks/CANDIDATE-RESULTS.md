# TASK-052 candidate1.0.4 package readiness

Candidate canonical440 `454b6b655c74e06e0942532ffb82f1dabce468777a8655cb1a56a5703fb85ce7` differs from combined portable-passingc939 only in pyproject version, uv.lock local-project version and package __version__. Dependency resolutions and every other source byte are unchanged. [Exact source](candidate-source.json), [patch](candidate-source.patch), [checks](candidate-checks.json). Candidate selection and owner conditional release authorization are manager-recorded; this is package readiness for independent review, not publication or final acceptance.

Existing `uv build` PASS; existing verify_distribution.py **29 checks PASS**, including clean wheel/sdist installs, version/console/git/module entrypoints, private and direct invocation, package interfaces/resources/configuration and existing installed tests, plus uvx/tool installation. [Build log](candidate-build.log), [verifier](candidate-distribution.log). Focused existing invocation/foundation/config/interfaces controls **98 PASS**, no failures/errors/skips, XML14.905s. [JUnit](candidate-focused.xml), [log](candidate-focused.log). Package init lint/format and git diff --check PASS. No full portable repeat for metadata-only changes; prior5779P remains qualified atc939 and later hosted gates must cover the candidate.

Wheel and sdist runtime content match all112 source files; sdist matches12 docs plus README, metadata, lock, license and notices. Separate clean temporary installs from each artifact independently match all112 runtime bytes, installed version1.0.4 and the exact console entrypoint. Temporary roots removed; owner Python/config untouched. [Archive/preservation proof](candidate-artifact-proof.json), [installed proof/program/commands](candidate-installed-proof.json).

Artifacts:

- dist/git_harness-1.0.4-py3-none-any.whl: 326792 bytes; SHA256 `894bd8e80231499b9c330dbad151d3f12d61f469675e6eca5877cf0ae7c832ab`.
- dist/git_harness-1.0.4.tar.gz: 337782 bytes; SHA256 `024544fb5344e3918abe123df64eeb0017ffac746cff0158b7dd214cc2e0f585`.

The accepted1.0.3 pair was moved without overwrite into works/dist/task052-prior-accepted-1.0.3. All72 preexisting distribution files were hashed and reverified; historical directories/pairs remain unchanged. Only the new1.0.4 pair is in the verifier's dist root. [Prior inventory](candidate-prior-artifacts.json).

All440 current source hashes reverified after build/install/test; root LICENSE preserved/index empty. No Native/model/hostedCI/source commit/index/push/tag/publication or owner config/trust/session/proof/lock/history action. TASK052 remains WORK; same reviewer package/candidate readiness, required hosted latest-client mock Native/portable gates and independent final acceptance remain. No claim that local package verification replaces those gates.
