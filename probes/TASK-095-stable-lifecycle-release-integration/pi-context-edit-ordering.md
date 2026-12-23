# Pi SDK edit checkpoint ordering

Current hosted source 7a25 advanced through managed startup and SDK append, then failed Core sync before B resume. The hosted sync exit detail/stderr is not retained; no literal runtime reason is inferred.

Source establishes a TEST precondition mismatch: storage.materialize creates an ownerless imported B file. storage.read_import deliberately refuses an extended ownerless import before decoding its suffix. storage.read_checkpoint instead accepts a continued branch only after the captured original owner is positively ended. Production guards remain unchanged.

Correction c1b0c1d2fa11abb249c82022a416f514af9e4be2 moves the same actual SDK synthetic error/null edit to captured A after normal exit and positive PID/birth-ended proof. Core checkpoints its loss while canonical events and physical prefix remain unchanged; the refreshed A checkpoint precedes the existing missing-source restore and B managed resume. This is SDK-produced synthetic coverage, not a natural provider-error or edited-file TUI-resume claim.

Owning Python control reproduces ownerless refusal and contrasts live/unknown refusal with an actual ended-child checkpoint, one cursor advance and no repeated loss. Full test_pi_storage.py + test_release_lifecycle.py + test_pi_native_suite.py: 142 passed. Ruff lint/format two files pass. No Native executed. Reviewer/1 source discussion independently supports this boundary; actual corrected hosted qualification remains pending. AG watchdog failure is separate and unexplained.

Fresh docs-inclusive 1.0.8 wheel/sdist rebuilt offline after the guide correction; offline verify_distribution: 29/29 passed. Runtime package inputs are unchanged by this three-path correction.
