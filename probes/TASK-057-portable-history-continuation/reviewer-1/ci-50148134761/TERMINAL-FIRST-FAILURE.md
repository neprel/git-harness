# CI4 terminal first-failure facts

Reviewer/1. Run50148134761 attempt1 at 7f04057b65bc7162ecaa55a976bcd476487cfcd8 / source d626 completed FAILURE: 12 successful jobs and sole macOS Native preparation failure (job154638424904).

Original official log: official-macos-job.log. Lines455–468 show normal Brew renderer installation completed at 2026-12-17T20:51:19.9365010Z. Next workflow command is uv sync --locked --dev. CPython3.12.10 creates .venv, resolves16 packages, and begins building the local git-harness package. At20:52:08.2498660Z uv reports failure resolving build-system.requires hatchling>=1.27: request to https://pypi.org/simple/hatchling/ failed after3 retries in47.4s, client error(Connect), operation timed out; process exits2. This is the first actual failing command. The log does not establish DNS, network route, registry availability, runner configuration or any deeper cause.

The next native confinement step is SKIPPED. The always-upload step fails because no works/reports/macos-native-acceptance-*.json exists; this is secondary, not the first failure. No client preparation/Native outcomes can be inferred. Normal Brew installation succeeded; the prior pending estimate was stale once this run terminated.

Downloaded final run/jobs/artifacts metadata and this missing official macOS job log once. Existing watch92946 is no longer available (Unknown process id); watch.log lacks terminal output, so no fabricated terminal watch exit is claimed. No replacement watch, rerun, cancellation, product edit, build/install, native operation or owner configuration query. Documentation92 push hold remains in effect pending manager diagnosis/action.
