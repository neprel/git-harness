"""Task-only inline facts from the ORIGINAL cycle; no queries, inputs or waits."""
import hashlib
import json
import os
import stat
from pathlib import Path


def install(namespace, root=Path('/reports/task045-cycle-observation')):
    closed = namespace.get('closed_cycle_details')
    if closed is None:
        from tests.native.cycle_observation import closed_cycle_details
        closed = closed_cycle_details
    count = 0
    seen = set()
    missing = object()

    def snapshot(case, event, frame=None, value=missing):
        nonlocal count
        try:
            report = case.report
            phases = report.get('phases', [])
            phase = phases[-1] if phases else report.get('antigravity_initialization', {})
            label = str(phase.get('phase', 'initialization'))
            view = case.view
            details = closed(report)
            row = {
                'event': event,
                'phase': label,
                'harness': phase.get('harness', 'antigravity' if not phases else None),
                'stage': phase.get('stage'),
                'wait_call_line': report.get('wait_call_line'),
                'view_status_cached': getattr(view, 'status', None),
                'cached_details': details,
                'cached_nonatomic': True,
                'last_read_error': report.get('last_read_error'),
                'last_cli': report.get('last_cli'),
                'original_value_kind': type(value).__name__ if value is not missing else 'not_evaluated',
                'original_value_is_none': value is None if value is not missing else None,
                'original_value_bool': value if type(value) is bool else None,
                'predicate_frame_supplied': frame is not None,
            }
            root.mkdir(mode=0o700, parents=True, exist_ok=True)
            if event in {'close-exited', 'before-cleanup'}:
                diagnostic = case.target.runtime_directory / 'diagnostics.log'
                row['product_diagnostics'] = {'path': str(diagnostic), 'result': 'absent'}
                try:
                    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
                    descriptor = os.open(diagnostic, flags)
                    with os.fdopen(descriptor, 'rb') as source:
                        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                            raise OSError('diagnostic export requires a regular file')
                        content = source.read(2 * 1024 * 1024 + 1)
                    if len(content) <= 2 * 1024 * 1024:
                        log_name = ('before-cleanup' if event == 'before-cleanup' else 'phase-' + label) + '-diagnostics.log'
                        (root / log_name).write_bytes(content)
                        row['product_diagnostics'] = {
                            'path': str(diagnostic), 'result': 'copied', 'file': log_name,
                            'bytes': len(content), 'sha256': hashlib.sha256(content).hexdigest(),
                            'scope': 'single resolved target file; readable prefix, not atomic during append',
                        }
                    else:
                        row['product_diagnostics']['result'] = 'existing_2MiB_bound_exceeded'
                except FileNotFoundError:
                    pass
                except OSError as error:
                    row['product_diagnostics'].update(result='unavailable', error_class=type(error).__name__)
                row['raw_pty'] = {'attribute': 'view.output', 'result': 'view_absent'}
                if view is not None:
                    raw = bytes(view.output)
                    if len(raw) <= 2 * 1024 * 1024:
                        name = ('before-cleanup' if event == 'before-cleanup' else 'phase-' + label) + '-terminal.bin'
                        (root / name).write_bytes(raw)
                        row['raw_pty'] = {'attribute': 'view.output', 'result': 'copied',
                                          'file': name, 'bytes': len(raw),
                                          'sha256': hashlib.sha256(raw).hexdigest()}
                    else:
                        row['raw_pty']['result'] = 'existing_2MiB_bound_exceeded'
            if frame is not None:
                # Use the EXACT original returned frame; no capture or cursor query.
                rows = namespace['controlled_view'](frame, case.env)
                row.update(frame_sha256=hashlib.sha256(frame.encode()).hexdigest(),
                           frame_empty=frame == '', frame_rows=len(frame.splitlines()))
                text = '\n'.join(rows) + '\n'
                (root / 'current-frame.txt').write_text(text)
                (root / ('phase-' + label + '-frame.txt')).write_text(text)
            payload = json.dumps(row, sort_keys=True)
            (root / 'current.json').write_text(payload + '\n')
            (root / ('phase-' + label + '-current.json')).write_text(payload + '\n')
            key = (label, row['wait_call_line'], event, row.get('frame_sha256'),
                   row['original_value_kind'], row['original_value_bool'], row['view_status_cached'])
            if key not in seen and count < 256:
                seen.add(key)
                with (root / 'events.jsonl').open('a') as stream:
                    stream.write(payload + '\n')
                count += 1
            if event == 'before-cleanup':
                (root / 'before-cleanup.json').write_text(payload + '\n')
                # Existing report only, no files/profile/provider bodies queried.
                (root / 'original-cycle-report-before-cleanup.json').write_text(
                    json.dumps(report, indent=2) + '\n')
        except Exception:
            pass  # Optional observation must not replace original behavior/errors.

    namespace['_task045_cycle_observe'] = snapshot
    return snapshot


REPLACEMENTS = (
    ('        self.report["wait_call_line"] = sys._getframe(1).f_lineno',
     '        self.report["wait_call_line"] = sys._getframe(1).f_lineno; _task045_cycle_observe(self, "wait-enter")'),
    ('            frame = self.frame(name, actions, seen)',
     '            _task045_cycle_observe(self, "frame-enter"); frame = self.frame(name, actions, seen); _task045_cycle_observe(self, "frame-return", frame)'),
    ('            value = predicate(frame)',
     '            value = predicate(frame); _task045_cycle_observe(self, "predicate-return", frame, value)'),
    ('                return value\n            if self.view.status is not None:',
     '                _task045_cycle_observe(self, "wait-return", frame, value); return value\n            if self.view.status is not None:'),
    ('        result = subprocess.run(\n            [sys.executable, "-I", "-B", "-m", "git_harness", *args],',
     '        _task045_cycle_observe(self, "cli-enter:" + args[0]); result = subprocess.run(\n            [sys.executable, "-I", "-B", "-m", "git_harness", *args],'),
    ('        assert result.returncode == 0, "public CLI failed: " + args[0]',
     '        _task045_cycle_observe(self, "cli-return"); assert result.returncode == 0, "public CLI failed: " + args[0]'),
    ('        command = "/quit" if name in {"codex", "pi"} else "/exit"',
     '        _task045_cycle_observe(self, "close-enter"); command = "/quit" if name in {"codex", "pi"} else "/exit"'),
    ('        while self.view.status is None:\n            self.view.pump()\n        assert self.view.status == 0, "normal foreground/native exit missing"',
     '        while self.view.status is None:\n            self.view.pump(); _task045_cycle_observe(self, "close-status")\n        _task045_cycle_observe(self, "close-exited"); assert self.view.status == 0, "normal foreground/native exit missing"'),
    ('            result = subprocess.run(\n                [str(self.workspace.bin / "opencode"), "service", "stop"],',
     '            _task045_cycle_observe(self, "service-stop-enter"); result = subprocess.run(\n                [str(self.workspace.bin / "opencode"), "service", "stop"],'),
    ('            assert result.returncode == 0\n\n    def observe_codex_completion',
     '            _task045_cycle_observe(self, "service-stop-return"); assert result.returncode == 0\n\n    def observe_codex_completion'),
    ('                if case.view is not None:\n                    case.report["forced_cleanup"] = case.view.close()',
     '                _task045_cycle_observe(case, "before-cleanup")\n                if case.view is not None:\n                    case.report["forced_cleanup"] = case.view.close()'),
)
PREFIX = '\nimport runpy as _task045_runpy\n_task045_runpy.run_path("/opt/task045-cycle-observer.py")["install"](globals())\n'
GUARD = '\nif __name__ == "__main__":\n'


def instrument(source):
    if PREFIX in source:
        raise ValueError('observer already installed')
    for old, new in REPLACEMENTS:
        if source.count(old) != 1:
            raise ValueError('exact existing cycle insertion is unavailable')
        source = source.replace(old, new, 1)
    if source.count(GUARD) != 1:
        raise ValueError('exact existing main guard unavailable')
    return source.replace(GUARD, PREFIX + GUARD, 1)
