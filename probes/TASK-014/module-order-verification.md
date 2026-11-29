# TASK-014 corrected module-order checkpoint

Product f54961b corrects only private module-record sorting to package-relative
strings. Originalreviewer accepted it in native-preflight-review/module-order-review.md.
The unchanged165JS bytes, db6aggregate pin, Node/CLI/addon versions and lock are
bound by staticimage evidence in native-module-order-static. Original failed
setup bundle and consumed authorization remain unchanged; no native retry yet.

From works/, uv run --locked pytest -q:2568passed/8native excluded on Mac3.13,
module-order-full.log. True branches3664/4300=85.20930232558139, separate from
combinedcoverage. Same2568pass/8native excluded offline LinuxARM3.12 installed
rebuiltwheel, truebranches85.34883720930233, module-order-linux/linux-report.json.
Private portable container removed after export; no hostmount/network/client/
SDK/model invocation. No native pin/dependency changes.

Build output dist/task014-module-order preserves older artifacts. Unchanged
distribution verifier29pass, cleanwheel45pass,91exactPython/TypeScript source/
wheel/sdist files verified: module-order-package/package-report.json and logs.
Source-native focused52pass, retained actualnpm package passes corrected static
verifier, and updated driver/sourcefake42pass. Ruff check/format pass.

Rebuilt artifacts and changed launcher/test input path are frozen in
installed-core-preflight-hashes.json. Controller/entry/P1-P3 oracles are unchanged
from accepted593abca; same two sequential TUIs, max3fixed MAIN/zeroAUX/one3600s
timer. Fresh destination installed-core-native-result-r1 cannot overwrite the
failed result. Return this exact package to originalreviewer before manager
grants a separate one-case execution. No capability/task/native acceptance claim.
