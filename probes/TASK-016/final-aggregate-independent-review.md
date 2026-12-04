# TASK-016 aggregate source/evidence review

Reviewer/1 accepts the local aggregate source/evidence packet8ef220a4 for clean
source041f084cc9246c7a984cc564f6b8014724497249. It is ready for the manager-selected
normal CI run. TASK-016 remains WORK/unaccepted; exact hosted CI and build-only
Release/artifact handoff are still required. [Independent verification](final-aggregate-independent-review.json).

Git tree IDs for works/, .github/ and specs/ equal accepted345a82e4 exactly.
The21 changed product paths since failed39e are precisely the independently
reviewed R1-R5 tests, marker policy and test documentation. Runtime, workflow,
specification, lock and product notice bytes are unchanged. Existing957342a7,
91248b91 andb01fe1ae source reviews and their independent focused tests/counters
are reused. The9edca536 assertion-mapping correction remains authoritative.

All11 packet log byte counts and SHA256 digests independently match. Full logs
confirm Mac4748PASS/18Native deselected/145.03s and Linux4742PASS/24deselected/
145.47s, both90.95% coverage and no skips. Linux's additional six deselections
are the explicit actual-Darwin kernel cases. Mac61 warnings remain in the log,
not suppressed. Ruff/333-format/map/dependencies/workflowlint and29distribution
checks have successful recorded exits; no product changes since these runs.

The initial Linux log remains byte-for-byte retained:4733PASS/9FAIL172.81s.
The exact nine failed node IDs equal the subsequent9PASS2.11s focused set.
Initial facts show umask000/profile0777, PID1sleep infinity and10zombies; metadata
tracebacks reject unverified directory permissions and the descendant wait shows
a zombie. The corrected container used umask022 and --init, then passed the same
nine and full suite with unchanged source/runtime. This supports correcting the
container environment; it does not isolate every process failure's physical cause
or justify changing product guards. Both container IDs independently absent in
docker ps -aq --no-trunc. No discarded failure or product workaround.

Local archive sizes/digests independently verified: wheel317968B SHA334e67d2
(identical to prior accepted wheel), sdist318600B SHAea795f31. All111 runtime
source files compare byte-for-byte to both archives. Sdist pyproject, lock,
LICENSE/notices, README and testing docs also equal exact041f084c source. Linux
installation111-file comparison is retained in the executor packet. These local
archives are not substituted for the later exact workflow owner-upload pair.

No redundant full suite or build replay: no unresolved source divergence or new
failure remained after the concrete environment correction, and the independent
narrow tests already covered the changed source. No Native/client/version/help,
inference, push/dispatch/Release/tag/publish/settings or product edit by reviewer.
Owner root LICENSE SHAfac6b5d1 preserved, as are peer changes. Manager may select
one coherent reviewed head for standard CI; no extra manual duplicate CI.
