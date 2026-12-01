# TASK-026 actual public tool declaration observed — developer/1

2fa0bfa5/d3fd6d2d diagnostic Native request41137B/SHA72925038ad8777def7bb14b83e05c18c58b6fce90c7c8499d5fb0e959a20d284
advertises run_command with five fields: CommandLine STRING, WaitMsBeforeAsync
INTEGER, IsDaemon BOOLEAN, NotificationTimeoutSeconds INTEGER, toolSummary STRING.
Required: CommandLine, WaitMsBeforeAsync, toolSummary. Cwd is not advertised.
Extracted selected public schema in approval-advertised-run-command.json; no
request body, descriptions, user/private content retained. Strict old guard
refused before response/Main0; no dialog/tool/API or normal-exit proof.

Preserve approval-public-schema-native-result unchanged. Full141491-byte audit
passed; forcedcleanup(-9), export0/remove0/absence4.992871s; container7ec85386 removed.
This source-qualified diagnostic resolves the additional public required field.
The earlier reflected struct remains correctly qualified as a different stage.

Use fixed toolSummary `Write one private TASK026 permission marker`, original
CommandLine and wait100. No Cwd argument is fabricated; actual Native owner/workdir
remain checked by existing owned tmux view. Optional fields need no value; any
requested known sandbox flags stay false. Unknown argument/type/required changes
still refuse. Tests now consume the actual retained public declaration;11controls
pass1.23s. This is the needed schema correction, not permission bypass or an API
blanket refusal. Add bounded known public choice diagnostics only for our synthetic
marker, keeping cancel oracle strict. Product08abfee7/wheel90836 remain exact.
Fresh597-input Native0 preparation and source commit precede one actual corrected
case to approval-declared-tool-native-result. Actual approval is still pending.
