# Foreground final QA checkpoint — developer/1

Product9b52b349 accepted independentlye739754e. Final package c278f868 wheel /
9c39139b sdist contains all109 exact Python/TypeScript bytes; import passes.
29 isolated installed distribution checks pass.273files Ruff/format pass.
Mac first full run:3037pass/one1s inert fake-tmux subprocess timeout/89.76%94.81s,
kept unchanged in foreground-macos.log. Exact same failing test recheck passes;
unchanged-source full recheck3038pass/89.77%95.25s. Independent full3038 also passed;
no cause inferred for the original timeout and no unrelated code changed.

Linux full3038pass/89.93%116.40s under QAmanifest9cb4ca16. Overall QA wrapper
result remains FAIL because the subsequent private installed CONFIG smoke
asserted the generated launch warning was on stdout, while common ConfigCommand
prints warnings on stderr. Exact assertion failure retained; this is a test output
channel defect, not a failed public CONFIG return code. Container removed/absence
verified; Native binary absent/executions0. The separate corrected command smoke
will test combined captured output and all preservation/idempotence assertions
without repeating the unchanged successful Linux full suite.

Source scripts, manifests, package report, original/recheck logs and Linux report
are committed as this checkpoint. Public commands/normal Native exit/worker cleanup
acceptance is still pending; no LAUNCH/lifecycle/full TASK026 or platform claim.
