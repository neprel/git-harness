"""Experimental kernel-object identity for a pinned native writer; no transcript writes."""
import fcntl
import os
import uuid
from pathlib import Path


def writer_snapshot(native_id, peer_pid=None, label=None):
    folder = Path(os.environ['CODEX_HOME']) / 'thread-writer-locks'
    original = folder / (native_id + '.lock')
    coordination = os.open(folder / '.coordination.lock', os.O_RDWR | os.O_NOFOLLOW)
    try:
        fcntl.flock(coordination, fcntl.LOCK_EX | fcntl.LOCK_NB)
        info = original.stat()
        record = {'path': str(original), 'device': info.st_dev, 'inode': info.st_ino, 'size': info.st_size, 'mode': info.st_mode & 0o777, 'mtime_ns': info.st_mtime_ns}
        if peer_pid is not None:
            matches = []
            for descriptor in (Path('/proc') / str(peer_pid) / 'fd').iterdir():
                try:
                    current = descriptor.stat()
                    if (current.st_dev, current.st_ino) != (info.st_dev, info.st_ino):
                        continue
                    lines = (Path('/proc') / str(peer_pid) / 'fdinfo' / descriptor.name).read_text().splitlines()
                    matches.append({'fd': int(descriptor.name), 'locks': [line for line in lines if line.startswith('lock:')]})
                except FileNotFoundError:
                    continue
            record['native_fd_locks'] = matches
        if label:
            witnesses = Path('/evidence/writer-witnesses')
            witnesses.mkdir(mode=0o700, exist_ok=True)
            witness = witnesses / (label + '-' + uuid.uuid4().hex + '.witness')
            os.link(original, witness)
            after = original.stat()
            assert (after.st_dev, after.st_ino, after.st_size, after.st_mode & 0o777, after.st_mtime_ns) == (info.st_dev, info.st_ino, 0, record['mode'], record['mtime_ns'])
            record['witness'] = str(witness)
        return record
    finally:
        fcntl.flock(coordination, fcntl.LOCK_UN)
        os.close(coordination)


def witness_state(record):
    path = Path(record['witness'])
    info = path.stat()
    assert (info.st_dev, info.st_ino, info.st_size) == (record['device'], record['inode'], 0)
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            held = True
        else:
            held = False
            fcntl.flock(descriptor, fcntl.LOCK_UN)
        return {'device': info.st_dev, 'inode': info.st_ino, 'writer_lock_held': held}
    finally:
        os.close(descriptor)
