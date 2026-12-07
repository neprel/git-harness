# TASK-031 initial independent review

Reviewer/1,2026-12-07. Preliminary only, not task acceptance. Read TASK-031,
existing OriginalTimerExit helper, subscription/lifecycle assertions and modified
ordinary-child regression. Parent TASK-030 is accepted; failed hosted CI remains
qualified in its [subsequent observation](../TASK-030/ci-aa41-independent-observation.json).

Independent old-helper reproduction from works/: separate uv Python process
imports channel_darwin, reads exact `aa41e549` helper using git show, then compiles
and executes that original source in the imported module namespace. pytest runs
the current modified existing
`test_actual_ordinary_python_status_is_not_inferred_from_nonchild_wait` cases.
The ordinary Python child remains held at stdin until observer control is entered;
the old zero-time control completes before release. Both status0 and status7
cases fail with `original timer exit was not positively observed`: **2 expected
failures in0.50s**, exit1. Status7 cannot reach its required nonzero-status refusal
boundary. This uses actual Darwin kqueue and ordinary Python processes, without
a coding client, repository/product edit, sleep or new deadline. Traceback source
rendering uses the current filename despite executing original compiled source;
the executed source is explicitly the Git aa41 version, not current helper bytes.

The proposed helper change uses control(None,1,None), preserving the original
captured PID/birth subscription, all event/filter/error/status checks and cleanup
ordering. Regression enters observation before releasing the child, so it tests
delayed arrival rather than pre-completed process collection. Source inspection
finds no initial objection. Final coherent revision/focused negative checks await
formal submission. No eventual historical CI timer result is inferred.
