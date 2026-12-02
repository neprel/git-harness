# TASK018 bounded Antigravity source-completeness assessment (Native0)

Binds actualkey-cleanup da94/3fea failure evidence and exactruntime hashes in
native-source-completeness.json. No new Native/API call, service/interface or
flush operation. Not a claim that no other Native implementation exists.

- storage.read replaces session through read_context.resolve, uses captured
  HOME/session_id and validates supplied history_path. It opens mode=ro, sets
  query_only and uses SQLite backup into an in-memory database, including
  committed WAL. It checks file identity/budget; no reuse of an earlier backup.
- ReadHistoryRequest(session,1) uses defaultcursorNone. history.decode reads ALL
  steps ORDERBYidx afterschema/integrity/cascade_id validation, not a cached
  eventcount or old cursor suffix. Actualreadonlyquery independentlycounts7
  Native rows/3completedplanners/lastUSER14/noWATCHmarker; directreader7events
  and unchanged6prefix pass beforeinvented10assert. No droppedrow/decoderloss
  or skippedcommittedWAL evidenced.
- runtime.context binds originalowner/process/home/view/NativeID and captured
  historyorigin. CallerHOME is deliberatelydifferent; read_context restores
  capturedsource. No newest-session lookup or UI-derivedNativeID.
- Existingverified native.invoke allows get-conversation-metadata/send-message;
  configuredRPCs are GetCascadeModelConfigData/SendUserCascadeMessage. No verified
  fullhistory export operation exists in this runtime. Retained MIT upstream
  antigravity reader is also SQLite/protobuf. Internal RPC/ELF names are leads,
  not verified callable interfaces.
- FEATURE012 R4 mentions hooktranscriptPath/log, but retained integration does
  not establish a complete alternative historyexport format for this mode.
  Copying/displayedNative text cannot manufacturepersistedevents. No new reader/
  API/flush has been introduced or run. This bounded audit found no already
  verified readable source path skipped by currentreader; it does not promise
  Native UI durability or establish a new support claim for an unverified log.

Actual delivery/freshStop/currentowner/workerstops/normalEOF and sourceprefix
remain independently required. Per manager/originalreviewer contract ruling,
removeonly inventedexact10persisted-event predicate. Require equality of ALL
actualreadableNativeportableevents and Core, originalprefix/order/provenance/
uniqueidentities and exactNative codec loss accounting; explicitly report known
displayedtrigger events absentfromNativepersistence. No silentdrop/Coreloss
waiver, UI→DB inference, syntheticrepair or unconditionalNativepersistenceclaim.
Originalfailed10oracles and allactualevidence preserved.
