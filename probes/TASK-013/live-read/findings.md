# Captured live-backend native history reads

Reader source `1fad4b6850ec965aae21be36e444fd6983d75cf7`; native completion at `a184b55e9a9fcc6b1093a1920af2fe7b929364b3` with the separately reviewed common completed-launch correction. Docs-only `184e067`. TASK-013 remains assigned and incomplete.

## Behavior and bounds

The Linux OpenCode adapter now supports READ_HISTORY through the exact enrolled, captured live native backend. It validates harness/SID/captured launch directory/boot/namespace, uses the existing official API export and stable cursor codec, and checks backend identity/liveness and the shared deadline after export. It returns the existing NativeSession, events, cursor and loss counters. A revoked or former Core view is not required to become CURRENT for reading. No registration/owner ledger repair, caller-profile fallback, native SQL access, source guessing or new persistence/interface field is added.

HTTP404, unverified/missing capture, wrong context, transport or dead backend return uncertain5; they are not MissingHistory attestations. Stable-prefix conflicts retain existing conflict6 behavior. Native writes/import recovery, cold origins/restarted backends, saved resume, macOS integration and full native/all-route acceptance remain incomplete.

## Verification

Seven focused reader cases use the real local API export/codec with only the captured-connection boundary stubbed: cursor/no-op/rewind conflict, missing or mismatched enrollment/harness/SID/cwd, HTTP404 and lost backend.117 reader/API/witness/interface checks passed. Exact1fad reader source full portable checks:1513 macOS3.12.13 and1513 disposable LinuxARM3.12.12; no skips and one deliberate native deselection. Coverage and exact Linux archive/driver in [verification.json](verification.json), mac-full.log and linux/. Lint/workflow/build/distribution checks passed. The later common retirement correction has239 focused checks and independent review; do not attribute the earlier full suite to that later source.

Final installed-wheel native proof has57 Python/TypeScript runtime files matching exact a184 source, wheelSHA3196aeeed44a9664dbec710e83e67fe656827d4d916bc0f5b0e1486375fff22b.29 distribution checks pass. The source/capsule/controller/wheel hashes are [snapshot-retirement.json](snapshot-retirement.json). Native binary2.0.23/LinuxARM, SHA371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671, official source0fd7e2829449b052abf0078666669302923d77af and existing native lock remain pinned.

The unchanged diagnostic controller uses an actual Core.run TUI in a nested configured custom-file target. Its first public sync checkpoints four exact official-export events, with the expected loss counters. A wrong caller HOME/state/password does not redirect the captured backend. Repeated sync adds0/changedfalse and keeps index bytes unchanged; registration/proof bytes remain unchanged. After an official API-created unrelated rootB becomes the real visible TUI view and registers, actual common _Synchronization.read of formerA uses its original enrollment/cwd/cursor, returns no new events and leaves canonical bytes unchanged. It does not revive A's old activation.

Final Core/TUI exit0, backend remains alive after view exit, official native service stop0, no forced TUI cleanup. Three deterministic provider calls serve only the explicit input/message fixture; read/sync/repeat/former-read make zero additional provider calls. Provider rejections empty. Existing metadata-only syscall audit, IPv4/IPv6/DNS denial and child audit controls pass; no host mounts, networknone, disposable container removed. See native-retirement/{controller,report,driver}.json. No paid inference.

## Preserved failed controls

Both earlier native-first and native-diagnostic at1fad proved current checkpoint/repeat and wrong-profile routing, then FAILED at unrelated B registration. They do not establish former-source reads or recorded Core exit0. Their finally cleanup was not forced, native stop0 and containers removed. The diagnostic differs only by read-only routes/error observations and shows `launch handoff is unverified`. Original and diagnostic exact capsules are first-exact.py and diagnostic-exact.py. Corrected final capsule changes only the exact source/archive/wheel (runtime launch.py/session.py) and keeps the diagnostic controller/route fixture identical. Completion retirement was independently reviewed first; no extra native retry campaign followed.

## Reproduction

From works/: `uv run --locked pytest`; inspect source-qualified logs rather than claiming the later correction was present. Focused correction command is in ../launch-retirement/findings.md. Build `uv build`; `uv run --locked python scripts/verify_distribution.py`; freeze with `uv run --locked python ../probes/TASK-013/live-read/generate.py a184b55e9a9fcc6b1093a1920af2fe7b929364b3`; run unused destination with `uv run --locked python ../probes/TASK-013/run-native-probe.py native-live-read.py live-read/UNUSED` under coordinated native slot. Preserve original failed capsules/results. Do not log generated native credentials or alter native lock/timeouts.
