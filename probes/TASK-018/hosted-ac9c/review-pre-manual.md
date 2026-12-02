# TASK-018 ac9 pre-manual hosted review — reviewer/1

Qualified CI46823880731 and PR Release46823880734 SUCCESS at exact
ac9ce28e4f47d213fde672e05d537b47077e2880. [Independent live API/ZIP evidence](review-pre-manual-evidence.json)
verifies13 artifact ZIP digests against GitHub, all six native report bytes and
all12 portable report bytes against saved evidence. Native11PASS/0failure-error-skip
includes the ONE shared five-switch cycle; these are not twenty native pairs.
All12 portable reports have3472PASS/0failure-error-skip and true branch coverage
85.0785..85.2282%, above85. Eight native foundation jobs and both workflow lint
jobs pass. CI has12 successful jobs; PR has12 successful jobs plus correctly
skipped native-acceptance, build and publish. No distribution claim from PR.

GitHub commit API shows PR checkout250e660aaa22b1906248c5295ba702b266382217
full tree28212f89e45704ebfe7976aac4259a6ea06d5c5c equals local rawac9 tree.
All works and .github source files are identical to independently reviewed
b961611b; existing source/controls and package evidence therefore apply.
The source-only worker correction now has a current hosted native pass. The
actual old ef08 exit syntax/cause remains unknown and its failed run stays failed.

ONE manual build-only run46825344541 has workflow_dispatch event/exact rawac9
head and is IN_PROGRESS at this observation. No completion, distribution or
whole TASK-018 acceptance is inferred. Its final gates and tested artifacts
still require verification. No second dispatch or local Native/image execution.

[Reproduce](review_verify_pre_manual.py) from repository works with
`uv run --locked python ../probes/TASK-018/hosted-ac9c/review_verify_pre_manual.py`.
Uses read-only gh API/downloads and local Git; no coding client/model, push,
workflow dispatch, cancellation, publication, tag or account action. The first
review script assertion incorrectly counted PR jobs as12 total rather than12
successful plus3 skipped; corrected the inspection assertion and verified actual
job conclusions. No product or requirement change resulted.
