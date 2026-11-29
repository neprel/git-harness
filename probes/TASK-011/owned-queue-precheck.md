# Standalone owned app-server queue source precheck

TASK-011 / CHANGE-008. Source-only; no native client launched. All files are
from official openai/codex commit360319d8dee62d87e2d59fc0c21805d79519cfed;
owned-server-source/manifest.json records exact Git blobs, URLs and SHA256.
Existing LICENSE/NOTICE are preserved. No user configuration change is needed.

message-processor.rs313-318 builds QueueStore for LocalThreadStore with Some
state_db; InMemory returns None. Lines334-366 construct QueuedItemService and
pass it into thread extensions without a managed-daemon condition.
app-server-extensions.rs82-84 installs queue whenever that service is Some.
thread-queue-processor.rs79-95 checks a direct root and calls enqueue; absent
service is unavailable (247). queue-extension-lib.rs installs the lifecycle
contributor and external-message watcher without a feature/config/managed gate.
queue-extension-service.rs265-282 persists enqueue once and wakes a loaded
thread; its dispatch invokes start_turn_if_idle, and on_thread_idle549-563
drains pending work except interruption. The actual owned native run must still
verify acceptance, idle/busy behavior and cleanup; source is no receipt.

Previously fetched managed-routing-source/app-server-lib.rs674 and1421-1487
shows the direct explicit --listen path shares the same initialized state DB;
state initialization failure is fatal. Normal LocalThreadStore/SQLite is the
source-supported candidate. InMemory or unavailable queue must stay unknown/
refused; product must not override user store/feature/trust configuration.
This precheck does not reuse a global daemon native result as owned-mode proof.
