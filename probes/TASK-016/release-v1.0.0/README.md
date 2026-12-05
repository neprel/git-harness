# git-harness 1.0.0 published and verified

[PyPI1.0.0](https://pypi.org/project/git-harness/1.0.0/) is public, non-yanked,
with wheel and sdist matching the exact tested Release artifact. The public page
reports Trusted Publishing/provenance for both files, exact commitfb58 and
Release47524966710. This is completed first publication under current owner R9
authorization; no manual upload or new owner setup action remains for1.0.0.

Repositoryneprel/git-harness, workflowrelease.yml, environmentpypi.
Tagv1.0.0→fb58d681d99ea7d0ae147cf4567ad5671873393c.
[ExactCI47522825603](https://github.com/neprel/git-harness/actions/runs/47522825603)
passed13jobs and original7f4ff86c acceptance/22BYTEEQUALexports. Sixportable
selections cover Python3.11/3.12/3.13 on Linux/macOS,4825Mac/4819Linux each/0FES/
branch85.613208..85.703919%. Both Native selections12PASS each, including one
shared cycle perOS. These are exact accepted pins/configured LinuxARM64/macOSIntel
modes; no twentyNativepair/generalarchitecture claim.

[Release47524966710](https://github.com/neprel/git-harness/actions/runs/47524966710)
identity/build/publish allSUCCESS, push/tag/attempt1. Identity receipt reuses
CI47522825603/attempt1 at exactfb58/mode tag-release/version1.0.0. Release does not
run CI again. Build receipt29checks passed, exact one distributions-fb58 artifact
15934783097; ZIP626055B SHA256
994ed27dbba13489da3862ac9201bc442fed7be4c10e079a0783facd69133d9b.

| Exact tested and public file | Bytes | SHA256 |
| --- | ---: | --- |
| git_harness-1.0.0-py3-none-any.whl |317968|334e67d27cf2fb40efb35daf03f609a4daf3e9faaa4c13b6b8eec4b28ddb0f09|
| git_harness-1.0.0.tar.gz |318546|61105cb4dd2a0b3baa6f62232ccfa33adc3b7244e7d66ba9e67d633e2ad8bf59|

[Workflow-pair verification](workflow-pair-verification.json): LOCALONLY reads of
originalreviewer cache/tmp/task016-review-release-47524966710,1ZIP/exact2files/
3raw/API metadata; hashes/lengths/0700/0600 and archive-member BYTEEQUAL verified.
All111 runtime.py/.ts files match exactrelease source and both distributions.
Metadata/consoleentrypoint/TSresources/MITlicense/upstreamxhluca notice verified;
sdist lock/README/docs/configuredinclude match exactfb58 and no tests/scripts/
tasks/agents/probes or JSON hook templates are shipped. Publish job has sole
OIDC permission,2download/publish steps, attestations enabled/skip-existingfalse,
no checkout/project code/rebuild. No local rebuilding or substituted artifact.

[PublicPyPI comparison](public-pypi.json) verifies version/name/files/sizes/
SHA256/non-yank against the exact workflow pair. [Clean public install](clean-pypi-install.json)
uses a NEW isolated venv/HOME and uv--no-config--no-cache publicPyPI index, not
a localwheel install.7commands passed: install, CLIversion/help, git-aliasversion,
prime and installed metadata/resources/runtime/defaults checks. All111 installed
runtime files equalworkflowwheel; defaults equal exactfb58. No Native clients in
smokePATH, Native invocations0, developer publication/tag/settings mutations0.
Privatecommandlog hashed; no user configuration changed.

The initial read-only archive probe assumed repository PUBLISHING.md was shipped;
approvedHatch sdist includesrc/docs/pyproject/uv.lock/README/LICENSE/THIRD_PARTY,
so that unsupported verifier assumption was removed. This was no package failure,
source modification, localrebuild or publication retry. Actual configured docs
were then byte-compared. Reviewer independently checks exactpair29smokes/public
bothfile bytes and final whole-task acceptance; developer does not self-accept.

All earlier failed/canceled runs, closed findings, source/fixture corrections,
old38bReleaseFAIL and scope limitations remain preserved. Original whole review
next; source and CI component acceptances alone did not closeTASK016.
