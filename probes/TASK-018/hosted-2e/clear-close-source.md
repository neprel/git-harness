# TASK-018 final-clear attached client retirement correction

Actual hooks86c/0f09 remains FAIL/be37409a: finalprivatePaneDead0/capsule300/audited1,
no primary controller error or cleanup flags exported. Python reproduction below
supports the missing fixture cleanup path, not retrospective proof of Nativecause.

Only maintained delta: final/clear normal teardown calls SAMEclose_attached_client
as fresh normal exit; helper permits repeat when both client/socket alreadyNone.
If clientNone but socket stillpresent it refuses, rather than hiding incomplete
cleanup. No other controller/probe/adapter/key/config/Native runtime changes.
Same old10s normal phase and15/85/90/103/360 bounds. No extra normalNative/model
calls or retry; hook-only private scope/publicconfiguration mapping unchanged.

ALL relevant paths audited (clear-close-paths.json): Scenario.exit and Scenario.run
both call shared normal close; the sole normal Scenario.tmux kill-server is inside
that helper. Failure cleanup keeps its bounded subprocess kill-server, same known
identity set, client reap during polling and idempotent FD/tempdir release. Init/
helper are the only normal socketNone assignments. No third clear/resume branch.
Main finally alwayscalls cleanup. This is a source audit, not a universal Native
completion claim or new generic framework.

Actual Python-only lifecycle control check_clear_close.py/clear-close-control.json:
normal helper +second idempotentcall =>passed/forcedFALSE; oldmanualkill-server/
socketNone =>failed/forcedTRUE; ordinary forced cleanup =>failed/forcedTRUE. All
three haveknownremaining[],FDsclosed/renderdirremoved/budgetnotexhausted and
containerabsence verified. Thus the old manual late branch reproduces the fixture
result overwrite without any Native/model request. Native/Core exit0 is NOTproved
by this control (Pythonpane termination is controlled test cleanup).

124focusedPASS9.00s/Ruff299; source-onlyimagec70facd163802f146a8a5bbb8e3350dc75dcbf74d9d76407db0ac5752278411f
retains111runtime/wheel237d/pins, exactsourceinspection followscommit. Intermediate
bb41 image (beforeidempotentguard) never Nativeexecuted. Existing source/map/
hookseparation proofs116170fd remainqualified. Originalexactsource/imagepreflight
before run_clear_close.py ONEordinary360/TENpositives-Agy-cycle excluded/no retry.
No product/probe/requirements/key change;018/finalgenuinehosted remainOPEN/016waits.

Exact734ffcd0/imagec70f source-onlyverification PASS391trackedworks/111runtime/
wheel237d/fivepins/Node/Piaddon/ARM/ONEordinarycollect. clear-close-provenance.json
and check_clear_close_image.py reproduce. Innerprogramcompile/acceptedD1finally
AST unchanged afterprefixnormalization. Originalcombinedsource/imagepreflight
requested beforeONEcase; no newNative yet.
