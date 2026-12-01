# TASK-018 finite event-selection correction

Manager explicitly selected this topology after original qualified17dee8d6/
d189e08e source preflight. Preserve that prior two-caller verdict/history.

CI PR: one reusable native gate, six containers/eleven unique Native nodes/one
shared cycle. Release PR: native gate and dependent release-artifact build both
skip by explicit event condition; six portable build/install jobs remain.
Release workflow_dispatch and owner-controlled tag push: native gate/all portable
checks and exact artifact build remain required, six containers/eleven nodes/
one shared cycle. Manual event cannot reach publisher; tag/identity/firstmanual/
exact artifact/OIDC policy unchanged. No native testcase skip within any executing
gate, no repeated global cycle peradapter, no additional owner gate/framework.

Only two Release job conditions plus existing workflow policy controls and docs
change. Native selection/pins/provider budgets/Docker/isolation/exit/export/absence
paths unchanged, so the original actual18Python-only orchestration controls are
reused without another run. Narrow source/event test/actionlint check requested
before corrected push; no Native/model execution in this correction.
