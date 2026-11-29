import os
import socket
import tempfile
from pathlib import Path
import pytest
from git_harness.activation import Budget
from git_harness.harnesses.codex import launch, owned, registration, storage
from tests.unit.test_codex_owned_launch import identity

@pytest.mark.parametrize('check', ['endpoint_identity', 'server_context'])
def test_native_unix_rendezvous_shape_is_supported(workspace, monkeypatch, check):
    with tempfile.TemporaryDirectory(prefix='gh-review-uds-') as directory:
        root = Path(directory).resolve()
        physical, alias = root/'physical', root/'control.sock'
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(physical))
            alias.symlink_to(physical)
            assert alias.is_symlink() and alias.resolve() == physical
            if check == 'endpoint_identity':
                launch._endpoint_identity(alias)
            else:
                binary = workspace.bin/'synthetic-native'
                selected = workspace.work/'selected.json'
                environment = {**workspace.environment, registration.REGISTRATION: str(selected)}
                facts = (identity(), os.getuid(), binary,
                    (str(binary), 'app-server', '--listen', 'unix://'+str(alias)),
                    workspace.work.resolve(), environment)
                monkeypatch.setattr(registration, '_snapshot', lambda process: facts)
                monkeypatch.setattr(owned, 'executable', lambda path, budget: binary)
                owned.server(identity(), alias, workspace.work, storage.native_home(environment),
                    Budget(1), selected=selected)
