"""Candidate fixture readiness counter; source prefix and controlled CLI only."""
import ast
import copy
import json
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace

BASE = 'd7a87018509b19b7013d57f51a37d97c44d02dc6'


def wait_initial_idle(target, caller, until, data):
    original = target.path.read_bytes(), (target.runtime_directory / 'owners.json').read_bytes()
    while True:
        left = until - time.monotonic()
        if left <= 0:
            raise TimeoutError('initial idle readiness exceeded existing controller end')
        assert original == (target.path.read_bytes(), (target.runtime_directory / 'owners.json').read_bytes())
        limit = min(10, left)
        check = cli(['check', '--target', str(target.path), '--json', '--timeout', str(limit)], caller, timeout=limit)
        if time.monotonic() >= until:
            raise TimeoutError('initial idle readiness exceeded existing controller end')
        assert original == (target.path.read_bytes(), (target.runtime_directory / 'owners.json').read_bytes())
        payload = json.loads(check.stdout)
        assert isinstance(payload, dict)
        assert payload['target'] == str(target.path)
        assert payload['agent_id'] == data['agent_id'] and payload['harness'] == 'opencode'
        assert payload['session_id'] == data['opencode']['session_id']
        assert payload['available'] is None or type(payload['available']) is bool
        state = check.returncode, payload['available'], payload['status']
        assert state in {(5, None, 'unknown'), (3, False, 'offline'), (0, True, 'busy'), (0, True, 'idle')}
        if state == (0, True, 'idle'):
            return check
        time.sleep(min(.05, until - time.monotonic()))


# Only compile the existing exercise prefix through its first MESSAGE admission.
# Its Native/product imports are replaced with controlled registration/binding.
source = subprocess.check_output(['git', 'show', BASE + ':works/tests/native/opencode/send_controller.py'])
original = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'exercise')
cut = next(i for i, n in enumerate(original.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Subscript) and ast.unparse(t) == "report['idle_cli_admission_exit']" for t in n.targets))
prefix = copy.deepcopy(original)
prefix.body = [n for n in prefix.body[:cut + 1] if not isinstance(n, (ast.Import, ast.ImportFrom))]
prefix.args.args.append(ast.arg(arg='until'))
helper = next(n for n in ast.parse(Path(__file__).read_text()).body if isinstance(n, ast.FunctionDef) and n.name == 'wait_initial_idle')
rows = []
for candidate, mode in [(False, 'unknown-then-idle')] + [(True, x) for x in ('unknown-then-idle', 'busy-then-idle', 'offline-then-idle', 'permanent-unknown', 'malformed', 'foreign-owner', 'foreign-session', 'foreign-agent', 'foreign-target', 'invalid-status', 'late-idle', 'expired')]:
    with tempfile.TemporaryDirectory(prefix='task016-OC-ready-', dir='/tmp') as temporary:
        root = Path(temporary)
        target = SimpleNamespace(path=root / 'record', runtime_directory=root / 'runtime')
        target.path.write_text('{}');target.runtime_directory.mkdir();(target.runtime_directory / 'owners.json').write_text('original owned proof')
        data = {'agent_id': 'controlled-agent', 'harness': 'opencode', 'opencode': {'session_id': 'controlled-session'}}
        clock = [65.0 if mode == 'expired' else 64.0]
        calls = [];messages = [];accepted_idle = [False]
        def cli(args, environment, *, timeout=10):
            calls.append((args[0], timeout))
            if args[0] == 'message':
                assert accepted_idle[0], 'MESSAGE before verified idle'
                messages.append(args);return SimpleNamespace(returncode=0, stdout='', stderr='')
            assert args[0] == 'check'
            if candidate:
                assert 0 < timeout <= 65 - clock[0] and float(args[-1]) == timeout
            payload = {'target': str(target.path), 'agent_id': data['agent_id'], 'harness': 'opencode', 'session_id': 'controlled-session', 'available': True, 'status': 'idle'}
            code = 0
            if mode == 'permanent-unknown' or len(calls) == 1 and mode.endswith('then-idle'):
                code, payload['available'], payload['status'] = {'busy-then-idle': (0, True, 'busy'), 'offline-then-idle': (3, False, 'offline')}.get(mode, (5, None, 'unknown'))
            if mode == 'foreign-owner':(target.runtime_directory / 'owners.json').write_text('different owned proof')
            if mode == 'foreign-session':payload['session_id'] = 'different'
            if mode == 'foreign-agent':payload['agent_id'] = 'different'
            if mode == 'foreign-target':payload['target'] = 'different'
            if mode == 'invalid-status':payload['status'] = 'unrecognized'
            clock[0] += 2 if mode == 'late-idle' else .2
            # In positive controlled cases this flag models the verified CLI result.
            accepted_idle[0] = candidate and mode in {'unknown-then-idle', 'busy-then-idle', 'offline-then-idle'} and payload['status'] == 'idle'
            return SimpleNamespace(returncode=code, stdout='bad JSON' if mode == 'malformed' else json.dumps(payload), stderr='')
        namespace = {'Path': lambda: root, 'json': json, 'cli': cli, 'read_registration': lambda value: data, 'binding': lambda *args: 'controlled-existing-binding', 'report': {}, 'time': SimpleNamespace(monotonic=lambda: clock[0], sleep=lambda delay: clock.__setitem__(0, clock[0] + delay))}
        fn = copy.deepcopy(prefix)
        if candidate:
            assignment = next(n for n in fn.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'check' for t in n.targets))
            assignment.value = ast.parse('wait_initial_idle(target, caller, until, data)', mode='eval').body
        module = ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(helper), fn], type_ignores=[]))
        exec(compile(module, 'original-exercise-prefix-and-candidate', 'exec'), namespace)
        # Prefix uses Path.cwd(); supply just that real filesystem boundary.
        namespace['Path'] = SimpleNamespace(cwd=lambda: root)
        passed = False
        try:namespace['exercise']('never-contacted', 'controlled-session', target, {}, 65);passed = True
        except (AssertionError, TimeoutError, ValueError):pass
        expected = candidate and mode in {'unknown-then-idle', 'busy-then-idle', 'offline-then-idle'}
        assert passed is expected and len(messages) == int(expected), (candidate, mode, passed, messages)
        rows.append({'candidate': candidate, 'mode': mode, 'passed': passed, 'check_calls': sum(c == 'check' for c, _ in calls), 'MESSAGE_calls': len(messages), 'existing_start': 0, 'existing_end': 65, 'final_time': clock[0], 'Native_invocations': 0})
print(json.dumps({'baseline': BASE, 'cases': rows, 'qualification': 'Existing exercise prefix and original admission assertions; controlled CLI/registration/clock boundaries only. Not the historical CLI status/reason or Native cause. Candidate helper remains probe code until coherent source implementation/review.'}, indent=2))
