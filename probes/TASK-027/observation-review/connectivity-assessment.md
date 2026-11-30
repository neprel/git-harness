# TASK-027 minimum normal connectivity matrix assessment

Reviewer/1 independently inspected pinned2.1.295 bytes244101600..244104300
using inspect-pinned-source.py from works with --at244101600 --span2700.
[Static report](reviewer-connectivity-static.json) verifies exact image/binary
hash, unstarted container/removal, Native0. No binary/source text is retained.

The ordinary preflight function builds BASE_API_URL+/api/hello and
TOKEN_URL.origin+/v1/oauth/hello, starts both fetches in Promise.all, gives each
a10s timeout, cancels response bodies and requires status200. Fetch has no method
override (ordinary GET) and uses the normal network configuration. A failed
result displays the observed connectivity UI. Thus preparing two fixed empty200
health responses, one per exact host/path with budget1each, is source-supported.
This is a normal connectivity mock, not an authentication or login bypass.

The actual r2 unexpected_get path was not retained. Source-supported health
checks plus terminal404/proxy503 are consistent with the failure, not proof of
its exact request. Preserve that distinction. No wildcard route or generic
success response is justified. Exact origin selection/defaults must be included
in the corrected matrix evidence; one canonical private mapping/SAN per required
host with normal verification suffices. Keep unknown routes and other traffic
rejected; do not forward the proxy or change account/config eligibility.

Preparation may include bounded rejected method/path capture without headers,
query or body, negative wrong-host/path/budget tests and positive verified TLS
checks for each matrix entry. No new product requirement or runtime architecture
is needed. Exact scripts/manifest and source/fake results require review before
NEW manager single-run scope. No native execution is authorized here; known
direct finalizer/task acceptance remain open.
