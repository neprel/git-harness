"""Ordinary Python bind/TLS proof; no Native client, host edit or OS mutation."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from tests.native.claude.channel_tls import certificates  # noqa: E402
from tests.support.native_isolation import confinement_command  # noqa: E402

tools = {"sandbox-exec": shutil.which("sandbox-exec")}
assert tools["sandbox-exec"] and os.getuid() != 0
bind = """import errno,json,socket,sys
with socket.socket() as listener:
 try:listener.bind((sys.argv[1],443))
 except OSError as error:print(json.dumps({'denied':error.errno==errno.EACCES}))
 else:print(json.dumps({'bound_without_listen':True}))
"""
controls = []
for address in ("127.0.0.1", "0.0.0.0"):
    for confined in (False, True):
        argv = [sys.executable, "-I", "-B", "-c", bind, address]
        if confined:
            argv = confinement_command("darwin", argv, tools)
        result = subprocess.run(argv, capture_output=True, text=True, timeout=5)
        assert result.returncode == 0
        actual = json.loads(result.stdout)
        assert actual == (
            {"denied": True} if address == "127.0.0.1" else {"bound_without_listen": True}
        )
        controls.append({"address": address, "confined": confined, **actual})

with tempfile.TemporaryDirectory(prefix="task028-tls-", dir="/tmp") as temporary:
    folder = Path(temporary)
    ca, certificate, key = certificates(
        folder, hostnames=("api.anthropic.com", "platform.claude.com")
    )
    script = """import json,os,ssl,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from tests.native.claude.channel_fixture import fixture
from tests.native.claude.channel_tls import verify_mock
from tests.support.native_isolation import verify_isolation
isolation=verify_isolation()
output=Path(sys.argv[2]); wire=json.loads(Path(sys.argv[3]).read_text())
with fixture(output,wire,Path(sys.argv[4]),Path(sys.argv[5]),mac_confined=True) as server:
 evidence=verify_mock(Path(sys.argv[6]),dict(os.environ),Path.cwd(),hostnames=('api.anthropic.com','platform.claude.com'))
 assert sum(server.counts.values())==0 and not server.rejections
 try:verify_mock(Path(sys.argv[6]),dict(os.environ),Path.cwd(),hostnames=('unlisted.invalid',))
 except AssertionError:wrong_name_refused=True
 else:raise AssertionError('certificate hostname was not checked')
 assert sum(server.counts.values())==0
print(json.dumps({'unprivileged':os.getuid()!=0,'child_external_denials':isolation['child_denials'],
 'loopback':isolation['loopback'],'canonical_TLS':evidence,'wrong_name_refused':wrong_name_refused,
 'provider_http_requests':0,'fixture_joined':True}))
"""
    support = Path.cwd() / "tests/native/claude"
    argv = [
        sys.executable,
        "-I",
        "-B",
        "-c",
        script,
        str(Path.cwd()),
        str(folder),
        str(support / "wire.json"),
        str(certificate),
        str(key),
        str(ca),
    ]
    result = subprocess.run(
        confinement_command("darwin", argv, tools), capture_output=True, text=True, timeout=20
    )
    assert result.returncode == 0, result.stderr
    tls = json.loads(result.stdout)
assert tls["unprivileged"] and tls["wrong_name_refused"] and tls["fixture_joined"]
print(
    json.dumps(
        {
            "bind_controls": controls,
            "confined_TLS": tls,
            "native_client_invocations": 0,
            "host_or_OS_mutations": 0,
        },
        indent=2,
    )
)
