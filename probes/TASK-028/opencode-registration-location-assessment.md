# OpenCode optional-location setup: concrete source counterexample

This assessment preceded the manager-approved implementation in
[the integrated correction](opencode-location-and-cold-readiness.md). Actual46943460175 launch failure
is missing selected registration file15s AFTER directory/PID/env/UI/input echo;
its plugin error is not retained, so this is not an actual-cause verdict.

## Verified pinned lifecycle

[Pinned source byte/blob facts](opencode-location-lifecycle-source-facts.json)
verify release2.0.23 commit0fd7e2829449b052abf0078666669302923d77af against the
existing TASK-013 official tree. Four newly read upstream sources are PRIVATE
outside Git,0700/0600; only URLs/blob/SHA/count metadata is committed. Existing
upstream evidence remains byte-for-byte unchanged.

- packages/plugin/src/tui/context.ts546 declares location as LocationRef|undefined.
- packages/tui/src/plugin/api.tsx154-155 exposes host.location.current through a
  getter; it is a live data value, not an immutable startup field.
- context/location.tsx22 defines current from data.location.info(ref()).
  client/src/solid/data.ts245 initially has empty location store;1837-1838 info
  returns stored info if present;1843-1849 syncInfo asynchronously obtains it.
- routes/home.tsx44-46 sets actual route/default location through an effect;
  context/location.tsx set/sync initiates server synchronization when connected.
- app.tsx376 nests PluginProvider below LocationProvider;1351 gates Home/session
  rendering on plugins.ready(). Plugin context.tsx182-194 awaits setup, remembers
  failures;639-646 disposes owned resources and propagates setup failure.

There is no synchronous API guarantee that context.location exists during plugin
setup. Our product plugin currently rejects !context.location BEFORE prepare or
registration. That invocation cannot begin native registration even if the
getter later becomes valid. A simple blocking await for location INSIDE setup
would also risk preventing Home's location-setting effect from mounting because
plugins.ready gates Home. Therefore do not implement a guessed polling wait or
use process.cwd/default location as native context.

## Reproduction without Native

From repo root with an already available Node supporting builtin TS stripping:

```
node probes/TASK-028/reproduce_opencode_optional_location.mjs
```

[Recorded result](opencode-optional-location-reproduction.json) executes the actual reviewed9c8bd34a
plugin.ts through Node's builtin stripTypeScriptTypes. Only Plugin.define,
registration and Bun.spawn are substituted with explicit fakes, helper arrays
use never-executed placeholders and platform is an injected Darwin/x64 value.
Actual file realpath runs; no native executable/installer/provider/inference is
invoked and no package/dependency is installed. It proves allowed initial
undefined location rejects before helper; later actual location does not restart
that failed invocation; fresh setup with ready actual context reaches fake bridge
and cleans up normally. This establishes a concrete source initialization gap,
not the physical reason for the hosted missing-file failure.

## Smallest candidate correction for manager coordination

Retain exact platform/version checks. Return an owned cleanup from setup so native
UI can finish mounting. Use existing Solid reactive primitives already used by
the registration bridge to start the EXISTING prepare/bridge chain ONCE when the
ACTUAL context.location becomes available. Capture its canonical directory,
retain prepare5s/current registration exact-context recheck; dispose the reactive
observer and any owned helper/bridge on plugin cleanup, reject stale completion.
No cwd/default substitution, new polling loop, native query, dependency, public
interface or timeout/guard weakening. Actual context never arrives => no enrolled
owner, existing unknown/registration failure behavior remains. No unbounded
helper process or background retry. An exact source correction/controlled cleanup
and late-context regression must be reviewed before any next native validation.

Manager subsequently approved this exact minimum lifecycle scope; the integrated
correction is submitted for independent source review. The
confirmed cold second-consumer correction is independent and uses the exact
already accepted readiness policy/bounds. Old2PASS2FAIL/120unknown and Agy902
remain. TASK-028 WORK/TASK-016 held; no Native/run/push/dispatch.
