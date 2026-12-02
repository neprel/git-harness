# Pi known-writer attribution question

Source finding, not a requirement change or proposed implementation approval.

Pinned SessionManager (`npm-source/dist/core/session-manager.js:553-625,632-696`)
keeps its active leaf in memory and appends/rewrites its assigned JSONL file in
the same native Node process. The retained source has no native SID writer-lock
or published PID registry comparable to Codex/Claude. Do not start a new client
or replay a native observation to infer inactivity.

The installed extension provides a positive live current-SID/file/leaf check.
Known native Node process death can establish that particular writer ended;
socket closure/view retirement alone cannot. A same-SID replacement can exist,
so a cold/fresh-import probe must retain independent known replacement checks.

Existing Core launch.py:inactive/guard already checks distinct known retained
references for the selected target. But HistoryStore's inactive_import calls
probe on the new ownerless native identity, and WriteHistoryRequest carries only
cwd/environment/events/projection/timeout. It does not carry the selected Core
registration file. The launched native child receives that exact file through
LaunchPlan.environment; a standalone sync --target custom.json does not.

The Pi adapter must not guess that configured default DIR/FILE identifies the
selected target when custom registrations can share one cwd. A sealed native
projection alone does not identify a replacement process or prove inactivity.
No new callback store, service, census, writer protocol or common API has been
implemented. Source implementation can continue for live probe/read, installed
configuration and ordinary owned launch while this cold/import binding question
is resolved.

Question for manager: confirm whether existing common known-reference checks
suffice for the fresh UUID import observation, or identify an approved way to
carry the exact known target/reference context into Pi's cold/import probe.
Until resolved, ownerless import activity remains unknown and no full import
composition or supported WRITE_HISTORY claim will be made.
