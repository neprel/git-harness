# TASK-026 reusable history source lead

Source-only, developer/1, 2026-11-30. No imports or upstream tests/scripts run.
Official upstream main still resolves by git ls-remote to the already pinned
`fefb719088dc0157b16f071065daa30434a0b980`. Applicable MIT-licensed source,
tests, format notes and validation script are copied byte-for-byte under
upstream/ with LICENSE and a URL/size/SHA-256 manifest. Root LICENSE unchanged.

[Upstream adapter](https://github.com/xhluca/session-migrate/blob/fefb719088dc0157b16f071065daa30434a0b980/src/session_migrate/formats/antigravity.py)
provides bounded standard-library SQLite/protobuf parsing and materialization,
consistent SQLite backups, exact schema/step validation, counted omissions,
new-ID admission, summary/cache publication and prefix-safe failure cleanup.
It verifies only Linux x86_64 builds1.1.16 and1.4.12. This is useful source for
reuse; it is **not proof of our1.5.20 ARM64 compatibility**. Do not remove its
pin guards or copy an old index/cache shape into the new version by assumption.

The known store is per-conversation SQLite plus picker summaries, with additional
protobuf summary cache required by1.4.12. Transcript logs are not the importer.
The source writer preserves visible text and supported tool linkage; private
thinking/system/image/compaction data is omitted and counted. The existing Git
Harness portable interfaces remain authoritative for incremental sync/recovery.
Its normal Gemini dummy-key/local endpoint test is another concrete mock lead;
its headless receiving run does not establish existing interactive TUI delivery.
Historical credential-copy helpers/scripts must not be invoked for this task.

Official1.5.20 release adds idle conversation compaction with deduplicated turn
metadata. Compare actual current native schema/metadata before adapting the old
codec. Retain license notices for any reused implementation. No dependency or
product code is added by this source collection, and the frozen offline CLI
inspection inputs/manifest remain unchanged.
