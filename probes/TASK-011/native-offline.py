"""First real pinned Codex launch: confined version then fixed loopback response."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import enable_loopback, run_audited_client, verify_audit, verify_isolation
from tests.support.offline_provider import offline_provider, Step
from tests.support.workspace import Workspace

output = Path('/evidence')
output.mkdir()
report = {'native_clients_executed': 0}
try:
    enable_loopback()
    report['isolation'] = verify_isolation()
    manifest = json.loads(Path('/opt/native/manifest.json').read_text())
    client = manifest['clients']['codex']['executable']
    root = Path('/tmp/first-codex')
    root.mkdir()
    workspace = Workspace(root)
    environment = workspace.environment
    environment['PATH'] = manifest['node']['directory'] + '/bin:/usr/local/bin:/usr/bin:/bin'
    environment['FIXTURE_API_KEY'] = 'local-dummy'
    report['audit_control'] = verify_audit(environment=environment, cwd=workspace.work, strace='/usr/bin/strace')
    def invoke(name, argv):
        report['native_clients_executed'] += 1
        result = run_audited_client([client, *argv], environment=environment, cwd=workspace.work, trace=output / (name + '.trace'), strace='/usr/bin/strace', timeout=40)
        (output / (name + '.stdout')).write_bytes(result.stdout)
        (output / (name + '.stderr')).write_bytes(result.stderr)
        report[name] = {'exit': result.returncode}
        return result
    version = invoke('version', ['--version'])
    assert version.returncode == 0 and version.stdout.strip() == b'codex-cli 0.165.0', version.stdout
    with offline_provider(steps=(Step(text='TASK011_FIXED_REPLY'),)) as provider:
        config = Path(environment['CODEX_HOME']) / 'config.toml'
        config.write_text('model = "fixture-model"\nmodel_provider = "fixture"\n'
            'check_for_update_on_startup = false\n'
            '[analytics]\nenabled = false\n[feedback]\nenabled = false\n'
            '[otel]\nexporter = "none"\ntrace_exporter = "none"\nmetrics_exporter = "none"\n'
            '[features]\nremote_models = false\nplugins = false\nremote_plugin = false\nrecommended_plugins = false\n'
            '[model_providers.fixture]\nname = "TASK011 loopback"\n'
            f'base_url = "{provider.url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
            'wire_api = "responses"\nrequires_openai_auth = false\n')
        result = invoke('exec', ['exec', '--skip-git-repo-check', '--json', 'TASK011_FIRST_SYNTHETIC_PROMPT'])
        (output / 'provider-requests.json').write_text(json.dumps(provider.requests, indent=2) + '\n')
        report['provider_rejections'] = provider.rejections
        report['provider_requests'] = len(provider.requests)
        provider.assert_clean()
        assert result.returncode == 0 and b'TASK011_FIXED_REPLY' in result.stdout
        assert len(provider.requests) == 1
    codex_home = Path(environment['CODEX_HOME'])
    rollouts = list(codex_home.glob('sessions/**/*.jsonl'))
    report['rollouts'] = [str(path.relative_to(codex_home)) for path in rollouts]
    for number, path in enumerate(rollouts):
        shutil.copyfile(path, output / f'rollout-{number}.jsonl')
    assert rollouts
    report['result'] = 'passed'
except Exception as error:
    report['result'] = 'failed'
    report['error'] = repr(error)
finally:
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'] == 'passed' else 1)
