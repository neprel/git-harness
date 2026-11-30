# TASK-027 source-only normal settings absence proposal

Actual r5 recorded GET /api/claude_code/settings404 after normal consent, policy
and rollout fetches. The bundle is preserved ina9c35e6; no delivery/Core/model
work occurred. Historical source proposal. The manager subsequently authorized the exact
settings/optional metrics preparation; see observation-bootstrap-preflight-results.md.
No Native scope is implied.

Pinned source inspected from an unstarted image, no Native execution:

- [Normal endpoint/auth path](static-observation-settings-response.json),
 223201600..223207600: non-gateway endpoint uses cn BASE_API_URL plus the actual
 settings path. Fixture has no gateway/custom-origin override.
- [Response disposition](static-observation-settings-disposition.json),
 223209500..223215500: normal GET explicitly accepts200/204/304/404.204/404
 returns success with empty settings, no checksum and none_configured; the404
 catch path also returns ordinary absence. No payload/schema/grant is required.
- [Bounded nearby bootstrap scan](static-observation-settings-bootstrap-bounds.json),
 223190000..223235000: only this normal API path appears. The same settings module
 has polling/backstop constants, not another normal API endpoint. This bounded
 scan does not claim a census of every later Native request.

Propose exact API Host GET /api/claude_code/settings, maximum1 fixed404{} response.
Keep its actual network status; classify this source-supported negative response
as expected, rather than marking unexpected-request. A successful absence result
does not enter the retry loop. Wrong host/path/query, second request or unknown
route still fails. No policy payload, cache edit, authentication exemption,
enterprise/Core-run flag resolver, schema, framework, forwarding or traffic
disable setting. Other bootstrap/model/time bounds remain unchanged.

Manager coordination and independent source assessment precede preparation;
negative bounds checks, refrozen exact inputs and original review must precede
any NEW manager single-run scope. No further Native invocation is authorized.
