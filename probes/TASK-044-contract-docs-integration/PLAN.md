# TASK-044 integration plan

Dependencies041/042/043 are independently closed; current source includes corrected
TASK-042 receipt preservation. No push, dispatch, publication, owner-native client,
session replacement or trigger is authorized by this plan alone.

1. Remove current-doc application release/CI-build support policy. Preserve actual
   setup/consent/interfaces, unsafe-input refusal, uncertainty, history losses,
   Python requirements, internal formats and raw historical evidence.
2. Resolve latest metadata and provision all five clients in the existing private
   Linux ARM64 Docker image. Existing checked Node/uv prerequisites and npm/archive
   integrity remain. A GitHub token is used only by official latest API acquisition:
   existing CI read token at the preparation step, BuildKit secret mount for Linux,
   step-only environment for macOS. It is absent from native execution and reports.
3. Run the existing isolated per-adapter cases and one shared cycle, using the
   current wheel, private HOME/state and fixed loopback mocks. Preserve required
   Main/history/ownership/normal-exit/cleanup/incomplete/admission assertions.
   Record actual latest artifacts and concrete contract drift. No older fallback,
   additional workflow, matrix, provider or mock framework.
4. Run portable/lint/installed package checks for each final correction. Before
   any push/dispatch, send manager the exact candidate revision, source/artifact
   receipt and existing CI execution plan for independent source assessment.
   Manager coordinates hosted CI and release selection; no independent dispatch.
   Hosted execution is the existing CI workflow for the exact reviewed SHA,
   retaining all current jobs and Linux/macOS per-adapter cases + shared cycle.
5. Prepare reviewable owner install guidance for the manager-selected patch.
   No version tag, publication or owner session/configuration/trigger change here.

Read-only local Docker observation: OrbStack supplies Linux/aarch64. Existing
.native-tools uv/uvx are Linux ARM ELF files; uv0.13.0 was checked inside the
existing private image without invoking any harness. Do not overwrite those
owner/local tools or reuse old native clients for latest acceptance. New acquisition
uses a distinct TASK-044 image, source and actual artifact manifest.

References: [Docker build secrets](https://docs.docker.com/build/building/secrets/),
[GitHub job token](https://docs.github.com/en/actions/tutorials/authenticate-with-github_token).
Normal download/package integrity is not an app release/build allowlist.
