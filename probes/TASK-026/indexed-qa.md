# Indexed/Core gate preparation QA — no Native execution

See indexed-preparation.md for the exact proposed finite scope. Frozen445inputs
indexed-manifest.json SHA256
f9620733ce584577e25d607b493d29417aeafa1aee54359fd0ea1f00b2aa5ec2.

86 focused macOS and86 Linux ARM tests pass, including product codecs/client/
receipt/selection/integration, the real Core round-trip R1 regression and fresh
candidate three-file publication/retained-original equality/no-replacement.
The Linux preparation verifies all445input hashes, installs the exact corrected
wheel offline/no-deps and imports the controller without Native. Native artifact
absent, network none/no mounts/ports, QA container removed and absence verified.
See indexed-linux.json. Ruff checks pass for all new case sources.

Reproduce source QA from works/ with
`uv run --locked python ../probes/TASK-026/indexed_prepare.py`.
Native execution has NOT occurred. Only after exact original review and finite
manager binding, execute indexed_execute.py from works/ with required
`--reviewed-source COMMIT --manifest-sha256 SHA` arguments. It verifies the source
commit's manifest, allcurrentinput hashes, native/wheel pins and installed source
bytes; refuses an existing indexed-result/ and never retries. Source commit and
manifest are supplied at the reviewed boundary without editing this driver.

The corrected product package is interface-core-package.json, exact source
106files. Full portable2943Mac/2943Linux, normal29installed package checks and
Core R1 details are in interface-core-correction.md. No new capability/full-task,
Core writer/import-recovery/reuse/lifecycle claim. Root owner LICENSE/AGENTS
edits remain untouched. No new Native authority follows from preparation.
