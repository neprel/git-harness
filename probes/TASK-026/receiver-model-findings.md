# TASK-026: receiver model state after successful load/API admission

Native0 offline continuation after f60820cc. [Inspector](inspect_receiver_model.py)
and [selected output](receiver-model-proof.json) read the pinned ELF descriptors
and already retained known synthetic reference snapshot. Run from works/:

```sh
uv run --locked python ../probes/TASK-026/inspect_receiver_model.py /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

The successful Native-created reference has one ExecutorMetadata row. Its field10
is CascadeConfig; field1 of that configuration is CascadePlannerConfig. Planner
field1 is plan_model enum; field28 is model_name string. The generator row's
planner_config(field3) records the same selected pair. Executor field17 is request
override config, not a portable default. The imported candidate has zero executor
and generator rows, including after Native's explicit missing-plan-model error.

The observed model enum1320 is named MODEL_PLACEHOLDER_M320, while model_name is
`gemini-3.8-flash-low`. This proves that replacing hyphens or deriving an enum name
from the selected slug is not valid. The pair belongs to this known reference,
not every receiver; do not hardcode it into the product or copy full config,
execution IDs, tool rules, permissions, system prompt, snapshots or other opaque
runtime fields. The MIT upstream constructor creates these tables empty too; it
has no applicable model initialization to reuse. Existing schema/SQL/wire reuse
and notices stay in place.

A source-supported minimal direction is to obtain only this selected model pair
from the actual receiving Native conversation's complete owned snapshot and
verify it against the current Native selected model ID. Then serialize only a
fresh minimal ExecutorMetadata.cascade_config.planner_config containing that
pair. A missing, ambiguous or changed selection must refuse; there is no fallback
model. Native selected-ID status metadata exposes ID/display_name/effort strings
in this pinned build; runtime currently discards them. Field presence alone does
not prove the current ID-to-planner-name equality; that needs a reviewed actual
receiving case. Do not relax the existing ancestry/identity/generation checks.

The present no-model first TUI has an empty ID and no executor metadata. It is
therefore not a usable source of a verified receiving model pair. A meaningful
successor could first create one explicit fixed-local-mock Native receiving
conversation with the configured model, verify current Core/model, retain only
selected model fields, stop that owner, publish the imported candidate, then
resume and verify the same installed receiving turn. This would have two fixed
mock Main calls total (initial reference plus receiving), not paid inference.
It needs a new exact reviewed source and finite binding; no run is authorized by
this note. No separate discovery prompt, new cache/global service/public model
option or fallback is proposed. Product correction is not implemented yet.

An alternative catalog API was inspected as data only: GetCascadeModelConfigs
in this pinned server returns an empty response. It cannot establish a selected
receiver model and is not proposed as a new transport. No Native/help/version or
provider request was executed during this analysis.
