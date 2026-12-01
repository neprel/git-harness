# Strict read-only committed WAL preview — developer/1

Implement the remaining approved run--print/sync--dry-run path without source
SQLite writes, new dependencies or common interface changes. Source component
only; no actualinstalled Native preview acceptance or capabilitypromotion yet.
The ordinary read path keeps its existing coherent SQLitebackup implementation.

## Why mode=ro and immutable are insufficient

Controlled synthetic SQLite3.46 experiment with an openwriter, checkpointed
schema and one committed WALrow: mode=ro sees1row but changes-shmbytes;
mode=ro&immutable=1 changes nofiles but sees0rows. These are observed local
facts, not a claim about everySQLiteconfiguration. Thus deleting the previous
Unsupported branch or adding immutable would not satisfy completeness and
no-change semantics. No owner's profile/nativebinary was used in this probe.

Source: [official SQLite file format](https://www.sqlite.org/fileformat2.html#wal_file_format),
[official WAL guide](https://www.sqlite.org/wal.html#read_only_databases).
WAL records carry page images, salts and cumulativechecksums; commit records
supply final databasesize. A reader uses latest matching pages through a valid
commit and ignores uncommitted updates. Reused WALs can retain older-salt tails.
The new privatehelper follows these documented primitives in memory rather
than asking SQLite to open the original database/WAL/sharedmemory files.

## Implementation

Owning antigravity/preview.py reads bounded regular main/WAL/journal files with
read-only/nonblocking/no-follow descriptors. It checks fileidentity/size/mtime/
ctime beforeafter each read and checks every pathname again after overlay.
Changing/replaced/appearing/disappearing sources refuse; reads/framework have
existing deadline checks and256MiB file/output bounds. It never reads or opens
-shm and creates no filesystemobject. Nonempty rollbackjournal is explicitly
unsupported by thispreview and refuses, rather than inventing recovery.

Validate WAL magic/version/pagesize/headerchecksum, current salts, rolling frame
checksums and boundedpagenumbers. Select last completecommit; apply its prefix
of validpageframes on a copied mainimage, truncate to committedpagesize. Earlier
salt frames stop replay as stale reset tails. Partial trailingframe is not a
committed frame. Bad completeframe/headerchecksums refuse. The existingcodec
normalizes WAL header bytes only on its in-memory inputcopy beforedeserialization.
Only SQLite:memory: is used afterwards, preserving capturedorigin, imported
cursor/projection, rawrowprefix authority and existing conflict behavior.
Storage.read selects this helper only when dry_run=True; ordinary reads keep
SQLitebackup. No cursorversion change is needed: portableevents/nativeprefixes
are identical. No usermodel/prompt/approval/delivery behavior changes.

ActualSQLiteuncommittedcache-spills can expose unfinishedchecksumframes. The
initial probe expected successfulcommittedprefix even then; three tests exposed
that assumption. The implementation deliberately refuses these uncertain
snapshots instead of skipping a badframe and silently returning a staleimage.
The tests now verify this explicit strictrefusal, alongside successfulcomplete
commits. Ordinary non-preview historybackup remains unchanged. No busy-WAL
success or damaged-file recovery claim is made.

## Verification and next step

Probe-only readonly_wal.py/test_readonly_wal.py establish6 realSQLitecases:
512/4096/65536pages, multiplecommits, uncommittedspillsrefused, oldsalttail after
reset, committedshrink, corruptchecksumsrefused and trailingpartialframe notapplied.
Product tests add actualNative-schema committedWAL full/delta read with andwithout
-shm, exactfilebytes/names/mtime unchanged, patched SQLiteconnection rejecting
all originalfileopens, source replacement/FIFO/symlink/nonemptyjournal refusal.
Core imported tools/images/summaries preview equals ordinaryread including
projection/context/cursor. Initial producttest harness errors (autousehome
folder/file-list assumptions) were corrected without changing algorithm.
All255Antigravityunit tests PASS2.75s; source/testRuff/format26 pass. Prior focused
62integration/write/preview tests PASS1.14s. Nativeexecutions0 for this component.

Original source review and fullmacOS/Linux installedQA/build/package next.
Then one meaningful Native-only savedhistory case can verify actual run--print
and sync--dry-run success, exactknownhistory and source/index/config unchanged,
without replaying savedresume as an acceptance objective. Preserve all earlier
unsupportedpreview results and other failures; no full026/release/route claim.


## Independent scope ruling — reviewer/1

Manager55ab6920 hold applies BEFORE parser acceptance. FEATURE005R5 permits
uncertainty when coldreading requires changes; FEATURE001R2 forbids print writes/
launch without temporaryfile exception. Successfulcoldpreview/customWALoverlay is
not required; this implementation is optional, not an approved necessity inferred
from previous remaininggap shorthand. PriorUnsupported4 safely refuses an
unimplementedcapability; literaluncertainty status/message can be aligned through
minimaladapter handling if required, without parser. No productionalgorithm/
Native/QA/package/cap promotion acceptance here. Detailedruling is in existing
remaining-acceptance.md; Native0/no product-peer-owner edits byreviewer.

## Scope ruling and production withdrawal

Manager55ab promotionhold and reviewer d03ee2e7 establish FEATURE005R5 explicitly
allows uncertainty when cold reading would require nativechanges; successfulcold
WALpreview is not a mandatory acceptance criterion. FEATURE001 print does not
write/launch has no approved ephemeralDISKcopy exception. PriorUnsupported4 is
truthful and safe for the unimplementedcapability. CustomWALparser is an optional
enhancement, not demonstratedtechnicalnecessity for this task. No ownerquestion
or new approvalprocess is needed merely to retain the conformingrefusal.

The executor therefore reversed ONLY the five owned production/test changes from
dd81106b, preserving thatcommit, originalprobes and exact
preview-optional-product.patch. Verified current allworks byte-equivalent to
accepted08abfee7 via gitdiff; owner/peer changes untouched. No Native/fullQA/new
package/capability promotion of the parser occurred. This report's earlier test/
algorithm details describe the retainedhistorical investigation, not current
production or algorithmacceptance. Any future optionalenhancement is separate
from finishing mandatoryTASK026. Continue independent approval/identity/trigger/
fallback/reusableacceptance work.


## Independent withdrawal verification — reviewer/1, 2026-12-01

1027a83b verified: ALL works files exactly equal independently accepted08abfee7
(gitdiff empty). The five production/test paths reversed exactly match the five
owned dd81106b paths; retained preview-optional-product.patch equals original
`git diff dd81106b^ dd81106b -- works/` BYTE-FOR-BYTE. Original optionalcommit/
probe history preserved, no product/parser acceptance or promotion inferred.
Prior independent3110full source verification6a8ab6ac applies to restoredbytes;
no redundant fullsuite/parser test required. Strict Unsupported4/config-only caps
restored, no Native/owner/peer/product edit byreviewer. Sourcewithdrawal accepted
within manager55ab/reviewerd03 scope; other approvedTASK026 work remains open.
