"""One private Claude TUI: observe rendered composer; never submit probe text."""
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

client, *arguments = sys.argv[1:]
socket = '/tmp/task012-composer.sock'
started = time.monotonic()
state = {'scope': 'terminal observations only', 'actions': [], 'snapshots': {}, 'forced_cleanup': False}
trace = Path('/evidence/tmux-screens.jsonl')
known = {}


def tmux(*args, data=None):
    remaining = 32 - (time.monotonic() - started)
    if remaining <= 0:
        raise TimeoutError('finite terminal observation deadline')
    return subprocess.run(
        ['tmux', '-S', socket, *args], input=data, text=True,
        capture_output=True, check=True, timeout=min(3, remaining),
    ).stdout


def identity(pid):
    try:
        fields = (Path('/proc') / str(pid) / 'stat').read_text().rsplit(')', 1)[1].split()
        return fields[19], fields[0]
    except FileNotFoundError:
        return None
    except (OSError, ValueError, IndexError):
        return ('unknown', 'unknown')


def screen():
    if Path('/evidence/unexpected-model').exists():
        raise RuntimeError('unexpected model POST; stop without another action')
    text = tmux('capture-pane', '-p', '-t', '%0')
    fields = tmux('display-message', '-p', '-t', '%0',
                  '#{pane_pid}\t#{pane_dead}\t#{pane_in_mode}\t#{bracket_paste_flag}\t#{cursor_x}\t#{cursor_y}\t#{pane_width}\t#{pane_height}\t#{pane_dead_status}\t#{pid}')
    row = {'elapsed': time.monotonic() - started, 'text': text, 'fields': fields.strip().split('\t')}
    for label, index in [('native', 0), ('tmux', 9)]:
        pid = int(row['fields'][index])
        current = identity(pid)
        if label not in known and current and current[0] != 'unknown':
            known[label] = (pid, current[0])
    try:
        native = json.loads((Path(os.environ['CLAUDE_CONFIG_DIR']) / 'sessions' / (row['fields'][0] + '.json')).read_text())
        row['native'] = {key: native.get(key) for key in ('pid', 'sessionId', 'cwd', 'status', 'procStart', 'pidDomain', 'version', 'kind', 'entrypoint')}
    except (OSError, ValueError):
        row['native'] = None
    with trace.open('a') as stream:
        stream.write(json.dumps(row) + '\n')
    return row


def action(label, *keys):
    tmux('send-keys', '-t', '%0', *keys)
    state['actions'].append(label)


def settled(label):
    time.sleep(.35)
    state['snapshots'][label] = screen()
    return state['snapshots'][label]


try:
    # Only this generated private workspace and dummy API key receive consent.
    tmux('-f', '/dev/null', 'new-session', '-d', '-s', 'only', '-x', '120', '-y', '40',
         '-c', str(Path.cwd()), 'exec ' + shlex.join([client, *arguments]))
    tmux('set-option', '-g', 'status', 'off')
    tmux('set-window-option', '-t', 'only', 'remain-on-exit', 'on')
    done = set()
    while time.monotonic() - started < 22:
        row = screen()
        compact = ''.join(row['text'].split())
        if 'Choosethetextstyle' in compact and 'theme' not in done:
            action('normal-theme', 'Enter'); done.add('theme')
        elif 'DoyouwanttousethisAPIkey?' in compact and 'key' not in done:
            action('select-private-dummy-key', 'Up'); time.sleep(.35)
            action('confirm-private-dummy-key', 'Enter'); done.add('key')
        elif 'Securitynotes:' in compact and 'security' not in done:
            action('normal-security-notes', 'Enter'); done.add('security')
        elif 'Accessingworkspace:' in compact and 'Yes,Itrustthisfolder' in compact and 'trust' not in done:
            assert str(Path.cwd()) in compact
            if '❯No' in compact or '❯2.No' in compact:
                action('select-generated-workspace-trust', 'Up'); time.sleep(.35)
            action('confirm-generated-workspace-trust', 'Enter'); done.add('trust')
        elif 'trust' in done and '?forshortcuts' in compact:
            settled('empty')
            break
        time.sleep(.15)
    else:
        raise TimeoutError('ordinary onboarding or empty composer not observed')
    action('type-without-submit', '-l', 'TASK012_UNSENT')
    settled('typed-ascii')
    action('clear-unsent-ascii', 'C-c')
    cleared = settled('after-clear-ascii')
    assert 'TASK012_UNSENT' not in cleared['text'], 'ASCII probe was not cleared'
    assert set(known) == {'native', 'tmux'}, 'known child identities unavailable'
    payload = 'TASK012_UNSENT_世界\nsecond line'
    tmux('load-buffer', '-b', 'task012', '-', data=payload)
    tmux('paste-buffer', '-p', '-d', '-b', 'task012', '-t', '%0')
    state['actions'].append('bracketed-paste-without-submit')
    settled('pasted-unicode-multiline')
    # Probe text is never followed by Enter. Ctrl-C is an observation, not a
    # product clearing policy. A failure stops the finite case without retry.
    action('clear-unsent-multiline', 'C-c')
    cleared = settled('after-clear-multiline')
    assert 'TASK012_UNSENT' not in cleared['text'] and 'second line' not in cleared['text'], 'multiline probe was not cleared'
    action('type-native-exit', '-l', '/exit')
    before_exit = settled('native-exit-before-submit')
    assert 'TASK012_UNSENT' not in before_exit['text'] and 'second line' not in before_exit['text'], 'probe remains before exit'
    exit_lines = [line.replace('\u00a0', ' ').strip() for line in before_exit['text'].splitlines()]
    assert exit_lines.count('❯ /exit') == 1, 'exact native exit composer not rendered'
    action('submit-native-exit', 'Enter')
    for _ in range(20):
        time.sleep(.1)
        row = screen()
        if row['fields'][1] == '1':
            state['native_exit_observed'] = True
            state['native_exit_status'] = row['fields'][8]
            break
    assert state.get('native_exit_observed') and row['fields'][8] == '0', 'native exit not verified'
    state['result'] = 'observed'
except Exception as error:
    state['result'] = 'failed'
    state['error'] = repr(error)
finally:
    # The private tmux server is created under the audited root. Never inspect
    # another server. The outer Docker driver removes the entire container.
    try:
        state['last_screen'] = screen()
    except Exception as error:
        state['last_screen_error'] = repr(error)
    try:
        tmux('kill-server')
        state['forced_cleanup'] = not state.get('native_exit_observed', False)
    except Exception as error:
        state['cleanup_note'] = repr(error)
    remaining = []
    for _ in range(20):
        remaining = []
        for label, (pid, birth) in known.items():
            current = identity(pid)
            if current and (current[0] == 'unknown' or current[0] == birth and current[1] not in {'Z', 'X', 'x'}):
                remaining.append({'label': label, 'pid': pid, 'observation': current})
        remaining_time = 32 - (time.monotonic() - started)
        if not remaining or remaining_time <= 0:
            break
        time.sleep(min(.05, remaining_time))
    state['known_children'] = known
    state['known_remaining'] = remaining
    if remaining:
        state['result'] = 'failed'
    Path('/evidence/tui-controller.json').write_text(json.dumps(state, indent=2) + '\n')
raise SystemExit(0 if state['result'] == 'observed' else 1)
