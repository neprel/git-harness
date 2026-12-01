# Generic worker exit checkpoint QA — developer/1

Sourceae39af68:98 focused PASS; fullmacOS3047PASS/12native deselected/89.80%/94.80s.
Full isolatedLinuxARM3047PASS/12deselected/89.95%/115.02s. Ruff+format267 PASS.
QA manifestefc2151a/497inputs, Native0/no artifact copied, container removal and
absence verified. Installed public CONFIG/prime smoke also passes unchanged.

Built wheel4e3b61d01ca2c49b83d5c7be05484f0e9f30de7c93227826e5d2b59aeccaf324,
sdistd8a56fc31d42205f9860e5dd62b9c543467b662e24d8e0d132942e6e6f994ac3 in
/tmp/task026-worker-exit-dist. All109package sourcefiles match both archives exactly;
extractedwheel import and unchangedCONFIGURE-only metadata PASS. No publication.

First isolated distribution verification FAIL is preserved in worker-exit-distribution.log:
child test command at verify_distribution.py181 returns nonzero; existing helper
assertion reports stderr only, which is empty. Exact failing test/underlying cause
are unknown; no product regression or transient-cause assertion is supported.
Meaningful diagnostic recheck changes ONLY that assertion in a temporary copied
script to include stdout+stderr. Same product/artifacts/tests PASS29checks in
worker-exit-distribution-diagnostic.log; worker_exit_distribution_diagnostic.py
reproduces. Original script/product unchanged, original FAIL not overwritten.
No fullMac/Linux replay performed for this diagnostic gap.

Separate actual installed product checker+actual frozen native-controller loader
and479focused Linux tests pass with Native absent: worker-exit-native-preparation.json.
New Nativecase manifest a4b1c0d6/532inputs, same ae39af68+4e3wheel. Container removed
and absent. This is preparation only: no actual Native/end capability acceptance.
Independent exactsource review is pending before direct Native longinterval case.
