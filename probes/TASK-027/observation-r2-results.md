# TASK-027 r2: native startup stopped at normal connectivity checks

The manager authorized one r2 invocation of332ca91/manifest12ec5c0a with the
unchanged837f819 wheel. It launched the pinned ordinary Claude TUI once, then
failed before any consent action or Core CLI operation.

- [Controller](observation-native-result-r2/controller.json): native launch
  attempts1, actions empty, CLI empty, no history, unexpected-request refusal,
  forced private fixture cleanup=true.
- [Capsule](observation-native-result-r2/capsule.json): all expected HTTP counters
  eval/policy/head/main/title0, unexpected_get rejection; rejecting proxy returned
  503 for raw.githubusercontent.com:443 and platform.claude.com:443. No forwarding.
- [Terminal](observation-native-result-r2/terminal.bin): native welcome followed
  by connection failure to api.anthropic.com with status404.
- [Trace](observation-native-result-r2/observation.trace): one successful exec of
  the pinned native executable, plus the Python/controller, cat renderer and
  ordinary helper processes. Raw read buffers remain undecoded.
- [Driver](observation-native-result-r2/driver.json): exit1, export0,
  container_removed=true. Original two failed setup bundles remain unchanged.

Native invocations1/model responses0. No channel payload was sent and no normal
consent input was supplied. Eligibility, delivery, busy refusal, transcript and
SessionEnd/EOF ordering remain unproved. Forced test cleanup is not automatic
receipt finalization. This single execution scope is consumed; no retry occurred.

## Source-only diagnosis, not an observed route

The fixture reports only unexpected_get, not its path. Do not label the actual
rejected route as established. Exact pinned source inspection at244100600..244103400
shows normal startup checks fetch two endpoints concurrently: BASE_API_URL plus
/api/hello and TOKEN_URL origin plus /v1/oauth/hello. Both require status200;
response bodies are cancelled. This is consistent with the preserved404 and
platform.claude.com rejection, but does not recover the missing request record.

[Lookup offsets](static-observation-health-lookup.json) and
[connectivity source offset/hash record](static-observation-connectivity-check.json)
come from an unstarted retained image. Native invocations during inspection0;
containers removed. No proprietary code or binary was retained.

The manager has been asked to coordinate preparation of only those bounded
normal health mocks, two private TLS hostnames and content-free rejected-method/
path diagnostics. No routing, policy grant, login exemption, alternate TLS
verification, new native execution or broader allowlist has been implemented.
Original reviewer assessment and exact revised preflight must precede any new
manager single-run scope. The direct finalizer remains absent/TASK-027 incomplete.
