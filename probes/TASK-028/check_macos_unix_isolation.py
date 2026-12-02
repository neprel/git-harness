"""Current profile: real private Unix/TCP success and child IP/DNS denial; Native0."""
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from tests.support.native_isolation import confinement_command

assert sys.platform == 'darwin' and Path.cwd().name == 'works'
with tempfile.TemporaryDirectory(prefix='task028-unix-current-', dir='/tmp') as root:
    program = (
        'import socket,sys,json;sys.path.insert(0,sys.argv[2]);'
        'from tests.support.native_isolation import verify_isolation;'
        'server=socket.socket(socket.AF_UNIX);server.bind(sys.argv[1]);server.listen(1);'
        'client=socket.socket(socket.AF_UNIX);client.connect(sys.argv[1]);'
        'connection,_=server.accept();client.sendall(b"x");assert connection.recv(1)==b"x";'
        'print(json.dumps({"unix_socket_loopback":True,**verify_isolation()}))'
    )
    command = confinement_command('darwin', [sys.executable, '-I', '-B', '-c', program,
                                           str(Path(root)/'s'), str(Path.cwd())],
                                  {'sandbox-exec': '/usr/bin/sandbox-exec'})
    result = subprocess.run(command, env={'HOME': root, 'PATH': '/usr/bin:/bin'},
                            capture_output=True, text=True, timeout=8)
    assert result.returncode == 0, result.stderr
    facts = json.loads(result.stdout)
    facts.update(platform=sys.platform, architecture=platform.machine(), os_release=platform.release(), native_invocations=0)
    Path(__file__).with_name('macos-unix-isolation-current.json').write_text(json.dumps(facts, indent=2)+'\n')
    print(json.dumps(facts))
