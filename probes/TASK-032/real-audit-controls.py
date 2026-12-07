import json
import socket
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, '/workspace/works')
from tests.support import native_isolation as native
from tests.support.workspace import Workspace

native.enable_loopback()
isolation=native.verify_isolation()
facts=[]
with tempfile.TemporaryDirectory(prefix='task032-real-audit-') as temporary:
    workspace=Workspace(Path(temporary))
    for code in (0,7):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1',0));listener.listen(1)
            command="import socket,sys;socket.create_connection(('127.0.0.1',int(sys.argv[1]))).close();print('out');print('err',file=sys.stderr);raise SystemExit(int(sys.argv[2]))"
            trace=Path(temporary)/f'local-{code}.trace'
            result=native.run_audited_client([sys.executable,'-I','-c',command,str(listener.getsockname()[1]),str(code)],environment=workspace.environment,cwd=workspace.work,trace=trace,strace='/usr/bin/strace')
            connection,_=listener.accept();connection.close()
            assert result.returncode==code and result.stdout==b'out\n' and result.stderr==b'err\n'
            assert 'AF_INET' in trace.read_text() and '127.0.0.1' in trace.read_text()
            facts.append({'scope':'loopback','root_exit':code,'stdout_stderr_exact':True,'audit':'accepted'})
        command="import socket,sys;s=socket.socket();errno=s.connect_ex(('198.51.100.1',9));assert errno!=0;raise SystemExit(int(sys.argv[1]))"
        trace=Path(temporary)/f'denied-{code}.trace'
        try:
            native.run_audited_client([sys.executable,'-I','-c',command,str(code)],environment=workspace.environment,cwd=workspace.work,trace=trace,strace='/usr/bin/strace')
        except native.IsolationUnavailable as error:
            assert 'non-loopback' in str(error) and '198.51.100.1' in trace.read_text()
        else:
            raise AssertionError('network audit was skipped')
        facts.append({'scope':'non-loopback denied','root_exit':code,'audit':'rejected'})
print(json.dumps({'ordinary_controls':facts,'isolation':isolation,'native_client_invocations':0},sort_keys=True),flush=True)
