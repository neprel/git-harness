# TASK-026 actual advertised run_command schema differs from reflected struct

Actual db22fb43/22bf837a request41137B/SHA36570065a6f2e41a141520bdf9633185fa9372e22bdfa1360e7682f08238f18a
has exactly one run_command declaration using parametersJsonSchema. Known fields:
CommandLine STRING, WaitMsBeforeAsync INTEGER, IsDaemon BOOLEAN and
NotificationTimeoutSeconds INTEGER. There is one further required field; its name
was not retained by the first bounded diagnostic. Cwd is absent. Condition was
unverified native argument. Do not guess the additional name or fabricate Cwd.

The original data-only Go proof concerns the selected reflected converter struct;
it does NOT establish the final model-advertised schema. Conditional mutation or
another conversion path is possible, but not yet proved. No claim of final-schema
absence of SafeToAutoRun or any other unrecorded field follows from that struct.

Preserve approval-declaration-native-result unchanged. Strict refusal happened
before any Main response/tool command/approval dialog/API. Full147108-byte audit
passed; forcedcleanup(-9), export0/remove0/absence4.872047s, containerfe094651 removed.
This is a diagnostic failure, not approval coverage.

Next meaningful diagnostic adds bounded public selected-tool argument identifiers,
types and required identifiers only (ASCII names<=64,<=32 fields), excluding
schema descriptions/request text. Existing unknown-argument/type/response gates
stay unchanged. Eleven private controls pass1.20s; unknown descriptions remain
absent from evidence. Freeze fresh source/input/output and Native0 preparation
before actual diagnostic. Product08abfee7/wheel90836 remain exact. Once the actual
advertised schema is observed, use its known arguments and existing owner-cwd
facts to prepare the permission case; do not add a tool abstraction or guess.
