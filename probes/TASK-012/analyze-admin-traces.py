"""Reproduce query-only process/mutation analysis; no native execution.

Run: uv run --locked python ../probes/TASK-012/analyze-admin-traces.py
from works/. Output stores syscall metadata only; raw writes contain no buffers.
"""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent


def completed_calls(path):
    pending = {}
    result = []
    for line in path.read_text().splitlines():
        match = re.match(r'^(\d+)\s+(.*)', line)
        if not match:
            continue
        pid, call = int(match[1]), match[2]
        if call.endswith(' <unfinished ...>'):
            pending[pid] = call.removesuffix(' <unfinished ...>')
        elif call.startswith('<... '):
            if pid in pending:
                result.append((pid, pending.pop(pid) + call.split('resumed>', 1)[1].lstrip()))
        else:
            result.append((pid, call))
    return result


def analyze(path, query_pid=None):
    calls = completed_calls(path)
    if query_pid is None:
        query_pid = next(pid for pid, call in calls if call.startswith('execve(') and '"agents", "--json"' in call)
    descendants = {query_pid}
    while True:
        count = len(descendants)
        for pid, call in calls:
            if pid in descendants and re.match(r'(clone|clone3|fork|vfork)\(', call):
                match = re.search(r'= (\d+)$', call)
                if match:
                    descendants.add(int(match[1]))
        if len(descendants) == count:
            break
    calls = [(pid, call) for pid, call in calls if pid in descendants]
    executable_calls = [call for _, call in calls if call.startswith('execve(')]
    return {
        'trace': str(path.relative_to(root)),
        'query_pid': query_pid,
        'descendants': sorted(descendants),
        'executables': [re.match(r'execve\("([^"]+)"', call)[1] for call in executable_calls],
        'mutation_metadata': [
            {'pid': pid, 'call': call}
            for pid, call in calls
            if (call.startswith('openat(') and re.search('O_WRONLY|O_RDWR|O_CREAT|O_TRUNC', call))
            or re.match(r'(rename|unlink|mkdir|chmod|fchmod|truncate|ftruncate)', call)
        ],
        'connects': [{'pid': pid, 'call': call} for pid, call in calls if call.startswith('connect(')],
        'exit_group': [{'pid': pid, 'call': call} for pid, call in calls if call.startswith('exit_group(')],
    }


results = {}
for name in ['native-admin-controls295', 'native-admin-fresh295']:
    directory = root / name
    report = json.loads((directory / 'report.json').read_text())
    active = json.loads((directory / 'native-admin-active.json').read_text())
    results[name] = {
        'active': analyze(directory / 'print.trace', active['query_pid']),
        'after_exit': analyze(directory / 'agents-after-exit.trace'),
        'active_difference': active['control_difference'],
        'after_exit_difference': report['admin_after_exit']['difference'],
        'note': 'Root invocation positive audit creates/removes temporary directory under work; preserve that mtime difference.',
    }
    if 'admin_fresh_configured' in report:
        results[name]['fresh'] = analyze(directory / 'agents-fresh-configured.trace')
        results[name]['fresh_difference'] = report['admin_fresh_configured']['difference']
(root / 'administration-trace-analysis.json').write_text(json.dumps(results, indent=2) + '\n')
print(json.dumps({name: {phase: value['executables'] for phase, value in data.items() if isinstance(value, dict) and 'executables' in value} for name, data in results.items()}, indent=2))
