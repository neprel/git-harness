"""One owned ordinary child, real reap then injected cleanup error; read only."""
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

from tests.conftest import fake_clock
from tests.unit.test_antigravity_native import current
from git_harness.harnesses.antigravity import native


def test_reaped_postspawn_error_must_not_mean_no_start(current, monkeypatch):
    session, _, _, _, _ = current
    original_popen = subprocess.Popen
    children, original_waits, waits = [], [], []
    flags = {'reaped_before_error': False}

    def popen(arguments, **kwargs):
        child = original_popen([sys.executable, '-I', '-B', '-c', "print('x'*70000)"], **kwargs)
        children.append(child)
        original_wait = child.wait
        original_waits.append(original_wait)
        def wait(timeout=None):
            status = original_wait(timeout=timeout)
            waits.append(timeout)
            assert timeout == .5  # Existing final cleanup, not the main I/O wait.
            flags['reaped_before_error'] = child.poll() is not None
            assert flags['reaped_before_error']
            raise OSError('controlled error AFTER actual owned child reaped')
        child.wait = wait
        return child

    monkeypatch.setattr(native, 'subprocess', SimpleNamespace(**dict(vars(subprocess), Popen=popen)))
    try:
        result = native.invoke(session, 'get-conversation-metadata', 15)
        assert len(children) == 1 and flags['reaped_before_error'] and waits == [.5]
        assert result.started is False and result.complete is False and not result.ok
        assert result.error == 'native client could not start'
        Path(__file__).with_name('control-result.json').write_text(json.dumps({
            'owned_ordinary_children': 1, 'successful_popen': True,
            'actual_os_reap_before_injected_error': True, 'existing_cleanup_wait_seconds': .5,
            'returned_started': result.started, 'returned_complete': result.complete,
            'returned_error': result.error, 'required_phase_truth': 'startedTrue/postspawn uncertainty',
            'actual_CI_exception': 'UNPROVED', 'native_harness_runs': 0,
        }, indent=2) + '\n')
    finally:
        for child, original_wait in zip(children, original_waits):
            child.wait = original_wait
            original_wait(timeout=.5)
            child.stdout.close()
            child.stderr.close()
