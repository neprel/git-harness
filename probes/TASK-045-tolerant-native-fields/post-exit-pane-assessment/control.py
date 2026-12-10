"""Exact retained dead-pane fields versus existing exit predicate; no Native."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.native.claude import controller


def test_exact_retained_normal_exit_rows_fail_only_early_pid_conversion(tmp_path):
    root = Path(__file__).resolve().parent.parent
    facts = json.loads((root / 'hosted-review-48470024655-attempt2/mac-first-failure.json').read_text())['failure_facts']
    receipt = []
    for fact in facts:
        query = fact['observation']['pane_query']
        assert controller.normal_exit_ready(query['fields']) is True
        output = tmp_path / fact['case']
        output.mkdir()
        tracked = []
        case = SimpleNamespace(client=None, phase='exit', started=0, state={}, output=output,
                               pane=901, track=tracked.append,
                               tmux=lambda *args: query['query_stdout'] if args[0] == 'display-message' else '')
        with pytest.raises(ValueError):
            controller.Scenario.screen(case)
        assert tracked == [] and case.pane == 901
        saved = json.loads((output / 'owned-screens.jsonl').read_text())
        assert saved['fields'] == query['fields'] and saved['query_stdout'] == query['query_stdout']
        receipt.append({'case': fact['case'], 'normal_exit_predicate': True,
                        'current_screen': 'ValueError before any PID tracking',
                        'cached_pane_not_adopted_as_query_pid': True,
                        'raw_query_preserved': True, 'native_runs': 0})
    assert len(receipt) == 2
    Path(__file__).with_name('control-result.json').write_text(json.dumps(receipt, indent=2) + '\n')
