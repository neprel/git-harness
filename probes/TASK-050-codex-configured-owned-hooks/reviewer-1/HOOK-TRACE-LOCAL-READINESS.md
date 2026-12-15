# TASK050 existing Native trace narrow readiness

Reviewer/1 verdict: **LOCAL READINESS PASS** at canonical440 `3152a5e8e6cb464a3d15db6f29667f2c08d9a6178dd8d3fe606ed328e7c7c405`, base2332dcd5d0c3d2fe37a5f6694a61682f57823481. Exact5 approved existing fixture/export/support/test paths. No concrete findings in this scope. Task WORK; no formal acceptance/transition, Native proof or hosted clearance.

## Source and mechanism qualification

Independently verified all440 disk hashes/canonical manifest and exact5 Git delta/frozen patch. Other435 files, runtime112/package/version/controller/workflow unchanged. Capsule AST becomes identical to base after removing only private RUST_LOG,top-level log_dir and the final closed-projection loop. Controlled actual TOML calls confirm only private CODEX_HOME/hook-trace is added and OTEL/configuration is unchanged. Commands/exec/parents/timeouts/returns/original assertions remain intact. Existing exporter functions are AST-identical; stripping the added finite validator/projection makes native_isolation AST identical, including16KiB failure limit.

Independently checked the exact rust-v0.177.4 tag paths/Git blobs/SHA256 for [startup file layer](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/tui/src/startup_orchestration.rs) and [TUI log name](https://raw.githubusercontent.com/openai/codex/rust-v0.177.4/codex-rs/tui/src/lib.rs), in memory only/no new source copies. Explicit top-level log_dir selects existing private file sink; its existing EnvFilter,nonblocking writer,target/noANSI and NEW/CLOSE span events support the proposed filter. Retained exact command_runner/dispatcher source confirms finite span fields/outcome meanings. This is source qualification, NOT actual Native log/filter/path validation; existing writer thread/IO can affect timing.

## Closed data and evidence

The reader bounds regular no-follow/nonblocking file reads to128KiB,lines to8192 and rows to32; rejects partial final lines,wrong span/target/non-CLOSE,quoted-ancestor lookalikes,missing/duplicate/unknown fields,wrong fixed labels/mode/scope/order/timeout. Eight span fields are checked; only finite event_name/source/display_order/command_outcome leave private context. Public record_failure revalidates exact keys/types/enums/order0..255/32row bound without trusting the reader. Raw line,ancestor context,path,command,payload,time/timeout and inferred status/slot are not exported. Only Codex failures gain the field through the existing native-failure.json/public report.

Independent ordinary-Python actual export→capsule projection→record_failure→persisted-file controls verified32rows and genuine duplicates/input order (3188B failure file),private-context omission,33row unknown rejection,existing final-export fallback when postcleanup is absent,and NEW/unknown rows yielding empty/no completion evidence. Extra public exit_code field is independently rejected. No Native/model/test-suite execution by reviewer. [Controlled chain](hook-trace-controlled-recheck.json).

Worker final XML251 cases (179progress+72isolation),0F/E/skips; initial247/1F and intermediate247P remain intact. Coverage/AST initial-control mistake is recorded, not erased; final focused -o addopts= follows existing convention, no coverage configuration changed. Existing tests cover six outcomes,malformed/unknown/partial/malicious context,missing/symlink/FIFO/directory/nonUTF8/oversize inputs and both validation/export boundaries. Focused lint/format/whitespace receipts pass.8new hashes plus548 prior entries across21 packets independently match; all prior26 reviewer files unchanged. Index empty/LICENSE preserved.

## Interpretation limits and disposition

`completed` means Native wait returned, INCLUDING nonzero child exits; it is NOT exit0 or a successful hook-summary result. No exit_code,error,invocation id,hook-summary id or direct link to captured Hook failed/main0 exists. Event/source/order/outcome are observed span metadata only. Display_order is not mapped to /bin/true or managed-hook slot without exact loader-order proof. Rows retain file order/duplicates across launches; no merged invocation history or relative callback chronology is invented.

Missing/unreadable/invalid file,missing CLOSE or empty accepted list is unknown/no completion evidence, not success or proven cancellation. First available postcleanup projection is preferred; empty list remains empty evidence,final copy is fallback for unavailable input. Snapshots remain non-atomic and may omit buffered writes. All-completed rows cannot resolve nonzero exits or invalid output; original managed-main0 scope and SAME functional marker/positive oracles remain binding.

No actual/historical Mac cause or identity is inferred; hosted49183750401 remains BLOCKED. No configuration slot mapping, Native validation, rerun or publication is authorized by this local verdict. No reviewer Native/model/CI/source/index/owner/publication action,new framework/service/subscriber/process/artifact/workflow/dependency/deadline. Manager controls next source window/qualification. Outbound native unavailable: persisted verdict/final reply use existing developer relay.

[Verification](hook-trace-local-verification.json); upstream [results](../HOOK-TRACE-RESULTS.md), [source](../hook-trace-source.json), [patch](../hook-trace-source.patch), [checks](../hook-trace-checks.json).
