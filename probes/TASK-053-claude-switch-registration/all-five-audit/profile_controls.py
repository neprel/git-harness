"""Source-level profile selection only; never execute native clients."""
import json
import tempfile
from pathlib import Path

from git_harness.harnesses.base import LaunchRequest
from git_harness.harnesses.codex import launch as codex, storage as codex_storage
from git_harness.harnesses.claude import launch as claude, storage as claude_storage
from git_harness.harnesses.pi import launch as pi, read_context
from git_harness.harnesses.opencode import launch as opencode, profile
from git_harness.harnesses.antigravity import foreground
from tests.support.workspace import Workspace

rows = []
with tempfile.TemporaryDirectory(prefix='task053-profile-') as directory:
    workspace = Workspace(Path(directory).resolve())
    base = dict(workspace.environment)
    for key in ('CODEX_HOME', 'CLAUDE_CONFIG_DIR', 'PI_CODING_AGENT_DIR',
                'XDG_CONFIG_HOME', 'XDG_STATE_HOME', 'XDG_DATA_HOME', 'XDG_CACHE_HOME'):
        base.pop(key, None)
    for mode in ('unset-default', 'distinct-custom'):
        env = dict(base)
        home = Path(env['HOME'])
        if mode == 'distinct-custom':
            custom = workspace.root / 'distinct-custom'
            custom.mkdir()
            env.update(CODEX_HOME=str(custom/'codex'), CLAUDE_CONFIG_DIR=str(custom/'claude'),
                       PI_CODING_AGENT_DIR=str(custom/'pi'), XDG_CONFIG_HOME=str(custom/'config'),
                       XDG_STATE_HOME=str(custom/'state'), XDG_DATA_HOME=str(custom/'data'))
        request = LaunchRequest(workspace.work, workspace.work/'selected.json', env)
        before = dict(env)
        for name, route, selected, key, fallback in (
            ('codex', codex._route, codex_storage.native_home, 'CODEX_HOME', '.codex'),
            ('claude', claude.route, claude_storage.native_home, 'CLAUDE_CONFIG_DIR', '.claude'),
            ('pi', pi.route, lambda e: read_context.agent_directory(e, workspace.work),
             'PI_CODING_AGENT_DIR', '.pi/agent'),
        ):
            result = route(request)
            assert result[0] == workspace.work
            assert result[1].get(key) == env.get(key) and (key in result[1]) == (key in env)
            assert selected(result[1]) == (home/fallback if mode=='unset-default' else Path(env[key]))
            rows.append({'harness':name,'mode':mode,'fresh_route_and_selection':'PASS'})
        result = opencode.plan(request)
        origin, effective = profile.selected(result.environment)
        root = home/'.local/share' if mode=='unset-default' else Path(env['XDG_DATA_HOME'])
        assert origin['database'] == str(root/'opencode/opencode.db')
        state = home/'.local/state' if mode=='unset-default' else Path(env['XDG_STATE_HOME'])
        assert origin['service_file'] == str(state/'opencode/service.json')
        assert result.environment.get('XDG_DATA_HOME') == env.get('XDG_DATA_HOME')
        rows.append({'harness':'opencode','mode':mode,'fresh_route_and_selection':'PASS'})
        # Antigravity has no adapter profile-dir override: native HOME is its root.
        agy_env = dict(env)
        if mode == 'distinct-custom':
            agy_env['HOME'] = str(custom/'agy-home')
        agy_request = LaunchRequest(workspace.work, workspace.work/'selected.json', agy_env)
        cwd, routed = foreground.route(agy_request)
        assert cwd == workspace.work and routed['HOME'] == agy_env['HOME']
        rows.append({'harness':'antigravity','mode':mode,'fresh_route_and_selection':'PASS',
                     'custom_meaning':'separate native HOME' if mode=='distinct-custom' else 'native HOME default tree'})
        assert env == before
print(json.dumps({'scope':'10 source-level fresh-route/profile cases; no resume/native acceptance',
                  'results':rows}, indent=2))
