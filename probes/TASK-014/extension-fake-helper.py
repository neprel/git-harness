"""Synthetic Core reply for extension-only Node checks. Never imports Git Harness."""
import json
import os
import sys
import time
from pathlib import Path

mode = sys.argv[1]
value = json.load(sys.stdin)
with Path('/tmp/fake-helper-calls.jsonl').open('a') as stream:
    stream.write(json.dumps({'mode': mode, 'value': value}) + '\n')
if os.environ.get('GH_PI_FAKE_REJECT'):
    print('git-harness Pi helper unverified: ' + os.environ['GH_PI_FAKE_REJECT'], file=sys.stderr)
    raise SystemExit(1)
if os.environ.get('GH_PI_FAKE_TIMEOUT') == mode:
    time.sleep(60)  # Owned child must be killed by the extension's finite timer.
if mode == 'prepare':
    result = {'target': '/tmp/fake-project/agent.json', 'launch_directory': '/tmp/fake-project'}
elif mode == 'register':
    context = value['native']
    result = {'version': 1, 'target': value['target'], 'session_id': context['session_id'],
              'owner': {'agent_id': 'synthetic-original',
                        'process': {'pid': context['pid'], 'created_at': 100.25},
                        'runtime_id': 'pi:' + context['session_id']}, 'context': context}
    Path('/tmp/fake-receipt.json').write_text(json.dumps(result))
    Path('/tmp/fake-endpoint').write_text(value['socket'])
elif mode == 'finalize':
    assert value['receipt']['owner']['agent_id'] == 'synthetic-original'
    assert value['native']['closing'] is True
    result = {'clean': True}
else:
    raise AssertionError('unexpected fake helper mode')
print(json.dumps(result))
