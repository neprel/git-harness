# TASK-018 ordinary owned TTY reader ordering probe

The reviewed ordinary mode still fails after ONE Enter on the exact known
Continue-without MCP selection (45486b97/df77fdea). Optional THIS was extra,
but removing it did not resolve the actual case. No wrong reader, hook defect,
TTY policy cause or product correction is established.

Source chain: launch.py Popen inherits terminal I/O; Claude launch.ENTRY routes
to supervisor.supervise, whose one Native Popen also inherits I/O. Their loops
poll/wait/register; neither relays terminal input. Managed hooks.main reads
bounded JSON stdin; SessionStart validates and returns, SessionEnd may finalize.
The mere existence of these readers does not prove they consumed terminal input.

Experimental files stay in probes only. reader_plugin wraps the existing audited
client call, substitutes a bootstrap importing CURRENT ordinary controller,
and extends the existing mandatory network trace with raw read/readv/write/writev
and process/close timestamps. ALL read/write payload buffers remain raw pointers;
no raw trace, argv, fdinfo, profile or screen is exported publicly. Original
controller/adapters/Native facts/key dispatch and cleanup are delegated unchanged.

At ONE exact default-decline Enter, snapshot already tracked owned PID/birth,
threads and descriptors sharing pane fd0 device/inode/rdev; ptmx descriptors
match their read-only fdinfo tty-index. Another snapshot occurs before original
cleanup. Bounds:256 known identities,256 threads/fds per process,4096 fdinfo
characters,0.5s snapshot cap,16MiB trace,64KiB exported scalar metadata. Exceeding
bounds fails the observation. No global census, other user process, TTY mutation,
new key/resend/permission/config/Native flag or timeout increase. Original
15s startup/85s controller/90s cleanup/103s audit/360s container bounds remain.

Counts are candidates bound to observed endpoint descriptors and thread sets,
not proof that an FD never closed/reused between snapshots, an unseen short-lived
process never read, or every possible input path was captured. Positive counts
need exact process/source/order assessment before any product inference. Zero
counts do not prove no input. Epoch timestamps reflect trace wallclock resolution;
no nanosecond latency claim. No automatic retry or input workaround follows.

Exact COPY-only image and hashes: reader-image.json; parent is reviewed9a42,
all391 works files still exact6ea/111 runtime/wheel237d/five pins/Node/addon verified
in reader-provenance.json. Local uv0.9.30 diagnostic, not CI0.13 acceptance.
Initial build incorrectly used the image-ID as a FROM reference, so Docker
attempted a failed metadata resolution; no artifact downloaded. Preserved in
reader-build-initial-fail.log; corrected to inspected existing local tag.

Actual Python private PTY control: reader-control.json. One master write and one
inherited same-TTY duplicate-descriptor readv observed; fd0-only would miss it.
Split/unknown PID/wrong FD/zero return/window negatives pass. Initial three
controls failed because the observer's own ephemeral /proc/self/fd iterator
closed during enumeration, skipping its whole process; per-FD disappearance now
skips only that descriptor. These failures were instrumentation failures, Native0.
Final bounded-fdinfo build reran and passed. No raw buffers exported, container
absence verified. reader-setup.json verifies4 exact probe files/bootstrap/ONE
ordinary-node collection/inner compilation and unchanged D1 driver finally AST.

Reproduce from works with uv run --locked --offline --no-sync python followed by
../probes/TASK-018/hosted-2e/{prepare_reader,check_reader,check_reader_image,
check_reader_setup}.py. Native0 so far. Original independent source/image
preflight precedes run_reader.py ONE ordinary node/ONE private container360.
All TEN positives/Antigravity/global cycle are excluded. No full-suite repeat or
new portable/hosted/whole-task PASS is claimed; TASK018 stays open and016 waits.

## Final exact role predicate correction

Managed hook argv contains the pinned GUARD -c import string rather than a
standalone module argument. Match the exact known hooks import substring, as
for the launch helper, so metadata is labeled hook rather than other-owned.
No PID/FD bindings, counts or Native actions change. Final COPY-only image
e2d1fd05c7c88daccf7dc5676c37dea3b9f1067fc149f3e05106ebbffa77680e
repassed actual Python PTY, bootstrap/ONEcollection/finallyAST,391works/111runtime/
pins verification. Prior5356 was never Native-executed. Native0/preflight pending.


## Independent probe source/image preflight — reviewer/1

Qualified SOURCE/IMAGE PREFLIGHT PASS for probe4ad98dce on imagee2d1fd05,
parent9a42. No maintained works file changed from6ea. The observer delegates
original keys and cleanup, requires the same one default Enter, and adds raw
syscall/owned endpoint metadata only. The mandatory network trace remains in
place; read/readv/write/writev use raw pointers rather than decoded buffers.
No product behavior, readiness test, key resend or deadline increase is added.

Independent Python-only PTY control reproduced one master write and one duplicate
fd readv, with split/window/wrong-PID/wrong-fd/zero-return negatives passing.
[Control result](review-reader-control.json). Independent bootstrap/setup verifies
four exact probe files, one ordinary-node collection, inner compilation and
unchanged accepted cleanup finally AST: [setup](review-reader-setup.json).
Independent image check verifies391 works files against6ea,111 installed runtime
files, wheel237d, five pins/locks, Node/addon and ARM;9a42 base-layer prefix and
four probe source hashes checked: [provenance](review-reader-image.json).
Reproducers are review-check_reader.py, review-check_reader_setup.py and
review-check_reader_image.py; execute from works using uv, without Native clients.
All independent control containers were removed and absence verified.

Qualification of the earlier bound wording:0.5s is a cooperative check between
processes, not a strict wall-clock cap inside a process/descriptor census.
The incomplete flag is exported, not automatically rejected by this plugin.
Count/size assertions fail observation when exceeded; an incomplete snapshot
must remain explicitly incomplete. Existing controller/audit/container deadlines
still apply, and the observation consumes time within them. Neither snapshot
completeness nor full input-path coverage is proved by these controls. Bindings
are endpoint candidates from sampled PID/birth/thread/fd metadata; FD reuse,
short-lived unsampled readers and wall-clock resolution limits remain. Positive
counts alone do not identify a defective reader; zeros do not prove no input.

No source/image blocker to the manager-coordinated ONE ordinary case/ONE
container360 observation, excluding all TEN positives/Antigravity/global cycle.
No automatic retry or runtime/key/config/TTY correction follows. Initial
instrumentation/build failures remain preserved. Actual reader ordering and
Native/hosted acceptance are not established; TASK018 stays open. Reviewer
Native/model/client executions:0. Local uv0.9.30 is not CI0.13.0 acceptance.


Final preflight binds4ad98dce/e2d1fd05c7c88daccf7dc5676c37dea3b9f1067fc149f3e05106ebbffa77680e.
The final delta changes only the hook role-label predicate to the exact import
substring used by configuration.py:21; endpoint bindings/counts/input are unchanged.
Independent PTY controls, setup and full image byte/pin checks were rerun on this
final image. Earlier5356 image was never used for Native execution. No actual
Native ordering result or cause is inferred from this source-only correction.

## Actual ONEcase result, developer/1

reader-results.json/reader-claude.json preserve1FAIL/0error-skip, bothsnapshots
completeflagsFALSE, onepty-masterwritev1byte andNativefd7read1byte, unchanged
MCPmenu/onboard537timeout. Driver/inner1/export-private-rm0/absenceTRUE.
reader-private-hashes.json retains737Bprivatehash/mode withoutscreencontent.
EndpointFD qualifications remain; no wrongreader/handler/bytevalue/semanticinput
claim or further Native. TENpositives excluded. See findings.md; independent
actualassessment pending.


## Independent actual reader4ad/e2d evidence assessment — reviewer/1

Qualified actual result is ONE ordinary FAIL,0 errors/skips. Selection/image,
aggregate/per-client reports, driver/inner exits1, private/report exports0,
removal0 and recorded absence agree. Independent image-filtered inventory is
empty. [Checked facts and private-screen hash](review-reader-actual.json).

Both endpoint snapshots report incomplete=false. Their recorded durations are
about16.4ms and24.6ms; the same Native PID52/birth and TTY descriptors0,1,2,7,8,9
are present. One Enter-dispatch interval precedes failure. The exported summary
records PTY master PID34/fd5 writev1 call/1 byte and Native PID52/fd7 read1 call/
1 byte within the selected window. No other sampled positive reads are reported.
The raw trace was not exported and cannot be independently reparsed here; counts
are qualified outputs of the previously controlled parser. Endpoint matching
retains FD-lifetime/unsampled-thread/process limitations. Aggregate counts do not
preserve individual call order, byte value or a causal write/read pairing.

The private737-byte screen matches its recorded SHA and0600 permissions; exact6ea
recognizer returns option2, Continue without. Timeout remains onboard537. Thus
fd0-only zero was insufficient to describe Native input, but the new result does
not prove semantic Enter acceptance, a wrong reader or Native handler defect.
No actual empty composer or ordinary pass is established. Source-only comparison
with accepted input recipes can inform a concrete next step. No unchanged-case
retry, arbitrary delay/key/config/TTY or product correction is authorized by this
assessment. TEN positives/Agy/global cycle and all failed records remain intact;
expanded alias case never ran. Reviewer Native/model executions:0; whole018 open.
