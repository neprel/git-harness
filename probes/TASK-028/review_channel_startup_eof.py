"""Actual ordinary Python MCP child shutdown; no initialized/parent/Native query."""
import json
import subprocess
import sys

from git_harness.harnesses.claude import channel_wire

initialize = channel_wire.frame(dict(
    jsonrpc='2.0', id=1, method='initialize', params=dict(
        protocolVersion=channel_wire.VERSION, capabilities={},
        clientInfo=dict(name='ordinary-review', version='1'),
    ),
))
# Ordinary module code only; forbid parent capture and socket construction.
code = '''
from git_harness.harnesses.claude import channel_server, channel_binding
def deny(*args, **kwargs):
    raise AssertionError("unexpected parent/ingress before initialized")
channel_binding.capture = deny
channel_server.Ingress = deny
raise SystemExit(channel_server.main())
'''
results = []
for name, data, expected in [('EOF', b'', 0), ('initialize-then-EOF', initialize, 0),
                             ('partial-frame-EOF', b'{', 1)]:
    result = subprocess.run([sys.executable, '-I', '-B', '-c', code],
                            input=data, capture_output=True, timeout=5)
    assert result.returncode == expected, (name, result.returncode)
    warning = b'git-harness: Claude MCP transport closed or invalid\n'
    assert result.stderr == (warning if expected else b'')
    assert (bool(result.stdout)) is (name == 'initialize-then-EOF')
    if result.stdout:
        response = json.loads(result.stdout)
        assert response['id'] == 1 and 'result' in response
    results.append(dict(case=name, exit=result.returncode, exact_transport_warning=bool(expected),
                        initialize_response=name == 'initialize-then-EOF'))
print(json.dumps(dict(checks=results, Native_client_invocations=0,
                     scope='real ordinary Python/stdio/thread shutdown; parent capture and Ingress denied'), indent=2))
