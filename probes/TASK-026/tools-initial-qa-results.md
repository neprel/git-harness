# Initial linked-tool QA before D1 correction — developer/1

Unaccepted source2151bff2: fullMac3076PASS/89.83%93.27s, isolatedLinux3076PASS/
89.99%115.03s, Ruff/format268, exact109wheel/sdist sources and extractedwheel
import pass. QA02261aaa/501inputs, Native0/binaryabsent/containerremoved+absence.
Wheel4e2104f6/sdist5af11d71 remain in/tmp/task026-tools-dist and tools-package.json.
InstalledpublicCONFIG/prime smoke passes. No distribution or actual Native tool
run was needed after reviewer69201477 found D1 complete-prefix bug. These files
remain source-bound to2151 and do NOT prove correctness or corrected acceptance.
Correction and new regressions are in tools-findings.md; new source/artifact/output
paths are required. Do not overwrite this initial QA evidence or reuse this wheel
for a receiving native tool proof.
