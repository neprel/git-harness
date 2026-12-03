# TASK-028 minimum Claude failure-fact stdout proposal

Manager requested this source-only direction after exact Claude47110327772:
three failed cases; uploader found one report then CreateArtifact ENOTFOUND,
artifact API0. The retained raw has none of the five selection keys or
failure_facts. Executed capture uses full fixed-size snapshots with a length
check and the runner writes all decoded stdout/stderr; pytest abbreviates the
report dictionaries. No additional inner cause can be recovered from the
existing API/log. The old three-failure/unknown-inner disposition stays intact.

## Minimum source plan, not implemented

- Only on **Darwin + Claude + adapter/acceptance + nonzero pytest result**, and
  only in the existing report branch, emit one compact bounded JSON line to the
  existing job stdout. Place it after the existing report save, before private
  case-directory cleanup. Reuse the **already parsed** failure_facts objects;
  no new file read, query, log, Native input/process, budget or artifact family.
- Project only the existing three literal case identifiers claude-ordinary,
  claude-imported and claude-channels; source error kind, Python basename and
  integer line; existing exit scalars; at most the existing four sanitized
  source frames; and the five current closed selection keys. Keep selection
  call1..4/predicate1..7/group1..4, missing-cause/selected bool or null; unknown
  fields are absent/null. Include existing wait_call_line if bounded integer.
  No arbitrary observation keys, error message, native stdout, terminal frame,
  request body, credentials, PID, path, worker object, report/pin dump or content.
- Require the existing case-count bound11 before projection/dedup; selected
  Claude case set is at most3. Bound the **whole** emitted UTF-8 line to the
  existing16KiB limit. Malformed/unknown/oversized data is unavailable, not
  fabricated facts or PASS. No stdout record on success, other clients/suites
  or Linux. The report file and all functional/negative oracles remain unchanged.
- Treat this output as optional: projection/encoding/write failure cannot change
  the original pytest exit, report, exception or cleanup path. Reuse the existing
  suppress(Exception) boundary for the optional operation. No periodic logger,
  stdout-tail workaround, larger capture, uploader retry or new dispatch input.

A source location identifies the fixture's failure point, not the Native cause.
A closed selection observation is not registration/consent/cleanup authority.
This duplicates only approved sanitized diagnostics across two existing
transports; it does not fix a Native failure or the GitHub upload service.

## Ordinary verification before original review

Use an ordinary fake pytest writer through the actual --inside runner path:
write the existing bounded native-failure.json/JUnit formats, return failure,
verify the report preserves the five selection facts while current stdout lacks
them; after the correction the same exit/report/cleanup remain and the one
allowlisted line survives loss of the report transport. No Native client starts.
Test null/malformed/unknown/out-of-range/oversized data, aliases/duplicates and
bounds; inject private arbitrary members and verify no value/path/PID escapes.
Test successful and nonselected routes produce no new line, broken stdout and
reader/encoding failure cannot mask the original result/error. Verify whole
runner execution AST reversal by removing only the gated optional emission;
cases/controllers/runtime/workflow/deadlines/oracles stay exact accepted source.
Return coherent source to original reviewer; only manager can select a further
exact Native validation. No Native replay is authorized by this proposal.
