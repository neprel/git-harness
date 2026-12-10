"""Read-only stage controls using existing worker fixture and real bootstrap code."""
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.conftest import workspace, isolated_environment, processes, fake_harness, fake_clock
from tests.unit.test_workers import worker_spec
from git_harness import processes as service, session
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ProbeResult, Activity
from git_harness.timers import TimerRuntime, TimerSettings

RESULTS = []

@pytest.mark.parametrize('stage,available,probe_delay,publish_delay,expected', [
    ('fast-idle', True, 0, 0, 'ready'),
    ('fast-unknown', None, 0, 0, 'ready'),
    ('slow-initial-probe', True, 15.01, 0, 'worker_start_timeout'),
    ('probe-plus-publication', True, 14.99, .02, 'worker_start_timeout'),
    ('before-child-bootstrap', True, 0, 0, 'worker_start_timeout'),
    ('timely-ready-during-last-sleep', True, 0, 0, 'ready'),
])
def test_actual_bootstrap_stage_controls(worker_spec, fake_harness, fake_clock, tmp_path,
                                        monkeypatch, stage, available, probe_delay,
                                        publish_delay, expected):
    events = []
    ready_path = []
    contexts = []
    state = {'polled': False, 'exit': None, 'terminated': False}
    actual_load = service._load
    actual_exclusive = service._exclusive_json
    actual_atomic = session.atomic_json
    log = tmp_path / 'controlled-child.log'
    monitor = service.WorkerSession(worker_spec, {'fake': fake_harness}, 15, 600,
                                    clock=fake_clock.monotonic)
    runtime = TimerRuntime(TimerSettings(None, 3600, None, None, 3600, 600, 15, None),
                           monitor, clock=fake_clock.monotonic, wall=fake_clock.now,
                           sleep=fake_clock.sleep)

    def probe(request):
        assert request.timeout == 15
        events.append('initial-availability-probe')
        assert actual_load(ready_path[0])['status'] == 'starting'
        fake_clock.advance(probe_delay)
        return ProbeResult(available, Activity.IDLE if available else Activity.UNKNOWN,
                           'controlled readiness only')
    fake_harness.probe = probe

    def initialize():
        events.append('initialize-under-child-lock')
        # A second descriptor cannot acquire the child's lock while init runs.
        with pytest.raises(GitHarnessError) as error:
            with session.mutation_lock(worker_spec.target, 0):
                pytest.fail('initialization lock unexpectedly free')
        assert error.value.code == 'lock_timeout'
        runtime.initialize()
        events.append('initialize-complete')
        assert actual_load(ready_path[0])['status'] == 'starting'
        assert runtime.next_check == fake_clock.monotonic() + 3600

    def exclusive(path, value):
        events.append('proof-or-record-publication')
        actual_exclusive(path, value)
        if publish_delay and str(path).endswith('.pid'):
            fake_clock.advance(publish_delay)

    def atomic(path, value):
        if value.get('status') == 'ready':
            events.append('ready-publication')
            observed['published_at'] = fake_clock.monotonic()
        actual_atomic(path, value)

    def close_context():
        while contexts:
            contexts.pop().__exit__(None, None, None)

    def enter_child():
        state['in_child'] = True
        try:
            context = service.worker(worker_spec, initialize, 15,
                                     ready_path[0], adapters={'fake': fake_harness})
            context.__enter__()
            contexts.append(context)
            events.append('child-entered-event-loop')
        finally:
            state['in_child'] = False

    class Child:
        pid = os.getpid()  # Real worker() publishes this actual process identity.
        def poll(self):
            if not state['polled']:
                state['polled'] = True
                if stage == 'before-child-bootstrap':
                    fake_clock.advance(15.01)
                elif stage != 'timely-ready-during-last-sleep':
                    enter_child()
            return state['exit']
        def terminate(self):
            state['terminated'] = True
            events.append('parent-terminate')
            close_context()
            state['exit'] = -15
        def wait(self, timeout=None):
            return state['exit']
        def kill(self):
            pytest.fail('controlled child should settle on termination')

    def popen(argv, **kwargs):
        # Execute exact OS mutation-lock acquisition at parent spawn boundary.
        with session.mutation_lock(worker_spec.target, 0):
            events.append('parent-spawn-lock-free')
        ready_path.append(Path(argv[-1]))
        return Child()

    observed = {}
    def load(path):
        parent_read = ready_path and Path(path) == ready_path[0] and not state.get('in_child')
        if parent_read and stage == 'timely-ready-during-last-sleep' and not state['polled']:
            fake_clock.advance(14.99)
        value = actual_load(path)
        if parent_read:
            observed['last_parent_read_status'] = value.get('status')
            observed['last_parent_read_at'] = fake_clock.monotonic()
            observed.setdefault('parent_reads', []).append([fake_clock.monotonic(), value.get('status')])
        return value

    def sleep(seconds):
        if stage == 'timely-ready-during-last-sleep' and not contexts:
            observed['sleep_started_at'] = fake_clock.monotonic()
            fake_clock.advance(.005)
            enter_child()
            ready = actual_load(ready_path[0])
            rows = service.read_workers(worker_spec.target, worker_spec.kind)
            matching = [r for r in rows if r['id'] == ready['id'] and r['status'] == 'running']
            assert len(matching) == 1 and service.worker_is_current(worker_spec)
            assert matching[0]['agent_id'] == worker_spec.owner.agent_id
            assert ready['record'] == service._record(matching[0], worker_spec.kind).public()
            assert matching[0]['pid'] == os.getpid() and ready['duplicate'] is False
            assert actual_load(service._proof_path(worker_spec.target, ready['id']))['fingerprint'] == service._fingerprint(worker_spec)
            observed['ready_passes_original_parent_validation'] = True
            fake_clock.advance(seconds - .005 + .001)
            observed['parent_woke_at'] = fake_clock.monotonic()
        else:
            fake_clock.sleep(seconds)

    monkeypatch.setattr(service, 'time', SimpleNamespace(monotonic=fake_clock.monotonic,
                                                        sleep=sleep))
    monkeypatch.setattr(service.subprocess, 'Popen', popen)
    monkeypatch.setattr(service, '_load', load)
    monkeypatch.setattr(service, '_exclusive_json', exclusive)
    monkeypatch.setattr(session, 'atomic_json', atomic)
    try:
        try:
            report = service.start_background(worker_spec, ('-c', 'unused'), 15,
                                               log_file=log)
            outcome = report['status']
        except GitHarnessError as error:
            outcome = error.code
        assert outcome == expected
        assert log.read_bytes() == b''
        assert state['terminated'] is (expected != 'ready')
        if stage in {'slow-initial-probe', 'probe-plus-publication'}:
            assert 'ready-publication' in events and observed['last_parent_read_status'] == 'starting'
            assert events.index('ready-publication') < events.index('parent-terminate')
        if stage == 'timely-ready-during-last-sleep':
            assert observed['parent_reads'][0] == [14.99, 'starting']
            assert observed['last_parent_read_status'] == 'ready'
            assert observed['parent_reads'][-1][0] >= 15
            assert observed['parent_reads'][0][0] < observed['published_at'] < 15
            assert observed['parent_woke_at'] >= 15
            assert observed['ready_passes_original_parent_validation'] is True
            assert 'parent-terminate' not in events
        if stage == 'fast-unknown':
            assert monitor._receipt is None and outcome == 'ready'
        if stage == 'timely-ready-during-last-sleep':
            Path(__file__).with_name('actual-timely-ready.json').write_text(json.dumps({'outcome': outcome, 'events': events, **observed}, indent=2) + '\n')
        RESULTS.append({'stage': stage, 'outcome': outcome, 'logical_seconds': fake_clock.monotonic(),
                        'events': events, 'last_parent_read_status': observed.get('last_parent_read_status'),
                        'empty_child_log': True, 'controlled_not_historical_cause': True, **observed})
        if stage == 'timely-ready-during-last-sleep':
            Path(__file__).with_name('timely-ready-result.json').write_text(json.dumps(RESULTS[-1], indent=2) + '\n')
    finally:
        close_context()


def test_write_control_receipt():
    assert len(RESULTS) == 6
    Path(__file__).with_name('control-results.json').write_text(json.dumps(RESULTS, indent=2) + '\n')
