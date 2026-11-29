"""Frozen1de counter proof with literal loopback GET and fake Popen; no native calls."""

import ast
import json
import subprocess
import tempfile
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from types import SimpleNamespace as NS

from tests.support.offline_provider import Handler, Step, offline_provider


@dataclass
class Identity:
    pid: int
    created_at: float


source = subprocess.check_output(
    ["git", "show", "1de8cc6:probes/TASK-011/owned-core-provider-controller.py"], text=True
)
nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in {"provider_state", "http_count", "write_import"}]
seen = []
original_parse = Handler.parse_request


def parse(self):
    ok = original_parse(self)
    if ok:
        seen.append({"method": self.command, "path": self.path})
    return ok


with tempfile.TemporaryDirectory(prefix="provider-http-counter-review-") as temporary:
    out = Path(temporary)
    scope = {"OUT": out, "json": json, "Path": Path, "CLIENT": Path("/fixture/codex"),
             "identity": lambda pid: Identity(pid, 1.0), "asdict": asdict,
             "ProcessIdentity": Identity, "process_alive": lambda identity: False,
             "psutil": NS(Error=RuntimeError), "report": {"known_native": []}}
    config = NS(subprocess=NS(Popen=lambda argv, **kwargs: NS(pid=777, poll=lambda: 0)))
    scope["import_config"] = config
    Handler.parse_request = parse
    try:
        with offline_provider(steps=(Step(),), max_requests=12) as provider:
            sentinel = object()

            def write(request):
                config.subprocess.Popen(["/fixture/codex", "app-server", "--listen", "unix:///tmp/gh-codex-import-synthetic/control.sock"], cwd=out)
                with urllib.request.urlopen(provider.url + "/models", timeout=2) as response:
                    assert response.status == 200
                return sentinel

            scope["ADAPTER"] = NS(write_history=write)
            exec(compile(ast.Module(body=nodes, type_ignores=[]), "<frozen exact observer>", "exec"), scope)
            assert scope["write_import"](object()) is sentinel
            assert scope["report"]["native_import_config_no_provider_HTTP"] is True
            assert scope["http_count"]() == len(provider.requests) == 0 and len(seen) == 1
    finally:
        Handler.parse_request = original_parse
print(json.dumps({"freeze": "1de8cc6", "real_loopback_HTTP": seen, "fixture_count": 0,
                  "false_no_HTTP_flag": True, "native_Docker_Popen_invocations": 0}, indent=2))
