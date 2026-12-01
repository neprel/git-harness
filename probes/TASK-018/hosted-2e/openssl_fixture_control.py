"""Exact old/current certificate setup with private PATH; no Native clients."""
import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
import pytest
from tests.native.claude import channel_fixture
from tests.native.claude.channel_tls import certificates

source=Path('tests/native/claude/channel_capsule.py')
old=subprocess.check_output(['git','show','02f42a5c:works/tests/native/claude/channel_capsule.py'],text=True)
new=source.read_text()
results=[]
for label,text in [('old',old),('corrected',new)]:
    module=ast.parse(text)
    if label=='old':
        statement=next(n for n in ast.walk(module) if isinstance(n,ast.Assign)
                       and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Name)
                       and n.value.func.id=='certificates')
    else:
        statement=next(n for n in ast.walk(module) if isinstance(n,ast.With)
                       and any(isinstance(i.context_expr,ast.Call)
                       and isinstance(i.context_expr.func,ast.Attribute)
                       and i.context_expr.func.attr=='context' for i in n.items))
    code=compile(ast.Module(body=[statement],type_ignores=[]),str(source),'exec')
    with tempfile.TemporaryDirectory(prefix='task018-openssl-control-') as temporary:
        root=Path(temporary);private=root/'private-bin';private.mkdir();folder=root/'tls';folder.mkdir()
        with pytest.MonkeyPatch.context() as patch:
            patch.setenv('PATH',str(private))
            namespace={'monkeypatch':patch,'tls':folder,'certificates':certificates,
                       'channel_fixture':channel_fixture}
            try:exec(code,namespace)
            except RuntimeError:
                assert label=='old'
                results.append({'source':label,'result':'expected missing tool','native_invocations':0})
            else:
                assert label=='corrected'
                assert all(namespace[key].is_file() for key in ('ca','cert','key'))
                assert os.environ['PATH']==str(private)
                results.append({'source':label,'result':'certificates generated, private PATH restored','native_invocations':0})
print(json.dumps(results,indent=2))
