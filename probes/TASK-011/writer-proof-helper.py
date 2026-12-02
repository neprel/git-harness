"""Linux-only experimental witness. Never product authority; native bytes untouched."""
import fcntl
import hashlib
import os
import stat
import uuid
from contextlib import contextmanager
from pathlib import Path


def process_identity(pid):
    root = Path('/proc') / str(pid)
    value = root.joinpath('stat').read_text().rsplit(')', 1)[1].split()
    return {
        'pid': pid,
        'boot': Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
        'start': value[19],
        'exe_sha256': hashlib.sha256(root.joinpath('exe').read_bytes()).hexdigest(),
    }


@contextmanager
def regular(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size != 0:
            raise ValueError('not an empty native lock object')
        yield descriptor, info
    finally:
        os.close(descriptor)


def object_id(info):
    return [info.st_dev, info.st_ino]


@contextmanager
def coordinator(home, expected=None):
    with regular(home / 'thread-writer-locks/.coordination.lock') as (fd, info):
        if expected is not None and object_id(info) != expected:
            raise ValueError('coordinator changed')
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield object_id(info)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)


def holders(info):
    key = f'{os.major(info.st_dev):02x}:{os.minor(info.st_dev):02x}:{info.st_ino}'
    rows = []
    for line in Path('/proc/locks').read_text().splitlines():
        parts = line.split()
        if key in parts:
            rows.append(parts)
    return rows


def held_by(info, peer):
    """Require both global kernel lock ownership and the exact peer's matching FD."""
    rows = holders(info)
    matching = [r for r in rows if len(r) == 8 and r[1:5] == ['FLOCK', 'ADVISORY', 'WRITE', str(peer['pid'])] and r[6:] == ['0', 'EOF']]
    if len(rows) != 1 or len(matching) != 1 or process_identity(peer['pid']) != peer:
        return False
    for path in (Path('/proc') / str(peer['pid']) / 'fd').iterdir():
        try:
            if object_id(path.stat()) != object_id(info):
                continue
            lines = (path.parent.parent / 'fdinfo' / path.name).read_text().splitlines()
            if any(line.startswith('lock:') and line.split()[2:] == matching[0][1:] for line in lines):
                return process_identity(peer['pid']) == peer
        except FileNotFoundError:
            continue
    return False


def capture_writer(native_id, peer_pid, label):
    """Explicit configured-operation publication only. Check/inspect never calls this."""
    assert str(uuid.UUID(native_id)) == native_id
    home = Path(os.environ['CODEX_HOME']).resolve(strict=True)
    path = home / 'thread-writer-locks' / (native_id + '.lock')
    peer = process_identity(peer_pid)
    with coordinator(home) as coord:
        with regular(path) as (_, info):
            if not held_by(info, peer):
                raise ValueError('native writer not held by exact peer')
            folder = Path('/evidence/writer-proof')
            folder.mkdir(mode=0o700, exist_ok=True)
            witness = folder / (label + '-' + uuid.uuid4().hex)
            os.link(path, witness, follow_symlinks=False)
            after = path.stat()
            assert (object_id(after), after.st_size, after.st_mode, after.st_mtime_ns) == (object_id(info), 0, info.st_mode, info.st_mtime_ns)
            with regular(witness) as (_, pinned):
                assert object_id(pinned) == object_id(info) and held_by(pinned, peer)
            return {'home': str(home), 'native_id': native_id, 'native_path': str(path), 'coordinator': coord, 'peer': peer, 'object': object_id(info), 'witness': str(witness)}


def inspect_writer(record):
    """Read-only files plus temporary advisory coordinator lock; unknown on ambiguity."""
    try:
        home = Path(record['home'])
        witness = Path(record['witness'])
        if witness.parent != Path('/evidence/writer-proof') or not witness.name:
            raise ValueError('foreign witness path')
        if witness.parent.is_symlink() or witness.parent.stat().st_mode & 0o777 != 0o700:
            raise ValueError('unsafe witness directory')
        if str(uuid.UUID(record['native_id'])) != record['native_id']:
            raise ValueError('invalid native id')
        path = home / 'thread-writer-locks' / (record['native_id'] + '.lock')
        if str(path) != record['native_path']:
            raise ValueError('native path mismatch')
        with coordinator(home, record['coordinator']):
            with regular(witness) as (_, info):
                if object_id(info) != record['object']:
                    raise ValueError('witness object changed')
                try:
                    with regular(path) as (_, current):
                        same = object_id(current) == object_id(info)
                except FileNotFoundError:
                    same = False
                if same:
                    return 'current' if held_by(info, record['peer']) else 'unknown'
                # A pinned, now-unlinked native object cannot be recycled while
                # this witness remains. An unexpected extra link/lock is ambiguous.
                if info.st_nlink == 1 and not holders(info):
                    return 'revoked'
                return 'unknown'
    except (OSError, ValueError, KeyError, TypeError):
        return 'unknown'
