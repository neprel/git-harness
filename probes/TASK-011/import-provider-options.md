# Imported Codex provider: concrete source-only alternatives

TASK-011 / f7041f6 independently assessed8582f03. No product change/native run.
All new official source at360319d8 is in import-provider-source, Gitblob and
SHA256 verified in manifest.json, original MIT LICENSE/NOTICE preserved.
The initial whole-tree API download was incomplete; it was discarded. Specific
complete files were fetched instead; missing config_api.rs404 was not evidence.

## Captured cause and adapted reference

Actual imported Cheader lacksmodel_provider. Copied nativeDB+WAL has Cprovider
emptystring/modelNone; Aproviderfixture/modelfixture-model. NativeTUI actual
Modelprovider``notfound and savedprivatebootstrapchildexit agree. Original
native session/header/modelhistory survive unchanged. Reference
upstream/src/session_migrate/formats/codex.py421-439 accepts a model_provider
argument and emits it; our adapted serialize omitted that parameter and field.
Reference defaultopenai alone does not establish destination selection.

Pinned rollout metadata.rs40-55 copies optional sessionmeta.model_provider to
ThreadMetadataBuilder; extraction141-159 builds using caller default. Existing
owned-server-source/thread-processor253-254 restores persistedprovider without
an explicitmodeloverride. Its has_model_resume_override290ff requires typed
model/provider or configmodel/reasoning override. This explains the actual
blankprovider configuration failure; no inference about old8fa startup cause.

## Native-supported configuration and override path

- config.rs389-408: config/read has cwd and returns config.model_provider optional.
- config_manager_service.rs120-162 delegates native load_config_layers(cwd),
  effective_config, requirements.apply_exact_to_config. This retains native user,
  project, profile/layer and managed precedence; do not reproduce it in Python.
- core-config.rs4005-4008: required provider > typed override > configuredprovider
  > native defaultopenai. More directly, provider_selection.rs history_model_provider
  already uses native config/read(cwd), then model_provider.unwrap_or(openai).
  This is a verified pinned-native fallback, not inferred reference/default.
- config_persistence.rs31-54: SessionFlags model_provider selects
  ResumeModelSettings::OverrideFromCurrentConfig. provider_selection.explicit_provider
  then returns actual config.model_provider_id while honoring required provider.
- app_server_session.rs2267-2280 passes currentmodel and explicitprovider for that
  mode. startup.rs659ff applies it to actual native TUI resume. Therefore a CLI
  -c model_provider=JSON_TOML_STRING_of_native_resolved_value can explicitly keep
  the selected current provider on an imported resume. No initialization turn.

## Alternative A: use the already owned backend for first imported resume

Recommended under manager's no-new-backend boundary. In existing owned launch,
AFTER executable/birth/parent/env/native peer/home/version verification and ready
endpoint, but BEFORE spawning the native TUI, identify an initial sealed import
through existing validated sidecar + exact prefix/cursor readback. Query that
same backend's read-only config/read(cwd). Resolve its optionalprovider exactly
as pinned native history_model_provider; validate nonempty/string/bounded value.
Append -c model_provider=<quoted value> to native TUI args for this initialimport
ONLY; existing native parameters select OverrideFromCurrentConfig and pass
resolvedcurrentprovider/model. Do not apply to ordinary native resume or an
alreadyextended native import; do not copy source provider or invent metadata.

Changes would stay private in codex api/launch/storage import recognition; no
Harness/public descriptor/proof fields, configfile writes, rawrollout rewrites,
sidecar rewrite, extra server, new thread, USER/providerHTTP or deadline increase.
Existing15s startup budget, all guards and originalreceipt/cleanup stay intact.
Cold write/read stays a verified portable projection, not a native-resume proof.
Native receiving oracle remains the existing Core run plus Cturn/context/prefix.
Limitation: until that owned initial resume, direct external codex resume of the
unbound importedfile can still hit the native blankprovider bug. Need manager
interpretation whether direct pre-run externalresume is required. Subsequent
native persistence/provider behavior still needs source/runtime verification;
no restored-native support or metadata-fix claim from this option alone.

## Alternative B: resolve provider at publication using a temporary native backend

Restores reference providerparameter and writes exactdestinationprovider into
new sessionmeta, so importedfile itself is usable by ordinary native resume.
Native config/read(cwd) through a bounded private temporary native app-server
would provide same true layer/required/default precedence. Reuse verified
owned-native process/peer/endpoint/cleanup primitives, no TUI/thread/providerHTTP,
no configrewrite/shareddaemon. FEATURE-005 R5 explicitly permits a bounded
official CLI with temporary scoped backend for an actual authorized history
operation, but manager's current scope expressly excludes a newbackend. This
alternative needs manager scope decision before implementation, not a silent
expansion. It adds cold-write native startup/cleanup and must preserve timeout,
writer/prefix/no-overwrite/readback gates; preview remains strictly nonmutating.

Do not implement a duplicate TOML/profile/project/trust resolver, hardcoded
fixture or unverified source/defaultprovider, or mutate native database/history
in place to repair the error. No change to common WriteHistoryRequest or new
configuration option is needed for either path. Await manager's choice and
originalreviewer concrete-source assessment; no implementation/native clearance
is asserted here. Preserve all failures, ownerAGENTS/LICENSE and task state.
