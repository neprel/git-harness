"""Strict read-only SQLite preview; source files are never opened by SQLite.

Algorithm source: https://www.sqlite.org/fileformat2.html#wal_file_format
Committed WAL pages are applied to an in-memory copy after checksum validation.
"""

import os
import stat
import struct

from ...history import HistoryConflict
from .history import MAX_DATABASE


def overlay(main, wal, budget):
    if not isinstance(main, bytes) or not 100 <= len(main) <= MAX_DATABASE:
        raise HistoryConflict("Antigravity preview database size is invalid")
    if not main.startswith(b"SQLite format 3\0"):
        raise HistoryConflict("Antigravity preview database header is invalid")
    if not wal:
        return main
    if not isinstance(wal, bytes) or not 32 <= len(wal) <= MAX_DATABASE:
        raise HistoryConflict("Antigravity preview WAL size is invalid")
    if main[18:20] != b"\x02\x02":
        raise HistoryConflict("Antigravity preview WAL and database mode disagree")
    magic, version, page_size, _, salt1, salt2, c1, c2 = struct.unpack(">8I", wal[:32])
    stored_size = int.from_bytes(main[16:18], "big")
    stored_size = 65536 if stored_size == 1 else stored_size
    if (
        magic not in (0x377F0682, 0x377F0683)
        or version != 3007000
        or page_size != stored_size
        or not 512 <= page_size <= 65536
        or page_size & (page_size - 1)
        or len(main) % page_size
    ):
        raise HistoryConflict("Antigravity preview WAL format is unsupported")
    byte_order = ">" if magic == 0x377F0683 else "<"

    def checksum(raw, state):
        first, second = state
        for x, y in struct.iter_unpack(byte_order + "II", raw):
            first = (first + x + second) & 0xFFFFFFFF
            second = (second + y + first) & 0xFFFFFFFF
        return first, second

    state = checksum(wal[:24], (0, 0))
    if state != (c1, c2):
        raise HistoryConflict("Antigravity preview WAL header checksum differs")
    view, frames, committed, pages = memoryview(wal), [], 0, 0
    frame_size = page_size + 24
    for offset in range(32, len(wal) - frame_size + 1, frame_size):
        budget.remaining()
        number, size, first_salt, second_salt, c1, c2 = struct.unpack(
            ">6I", view[offset : offset + 24]
        )
        if (first_salt, second_salt) != (salt1, salt2):
            break  # SQLite can leave older-generation frames beyond a reset WAL.
        if not 0 < number <= MAX_DATABASE // page_size or size > MAX_DATABASE // page_size:
            raise HistoryConflict("Antigravity preview WAL page exceeds limit")
        page = view[offset + 24 : offset + frame_size]
        state = checksum(page, checksum(view[offset : offset + 8], state))
        if state != (c1, c2):
            raise HistoryConflict("Antigravity preview WAL frame checksum differs")
        frames.append((number, page))
        if size:
            committed, pages = len(frames), size
    if not committed:
        return main
    size = pages * page_size
    result = bytearray(main[:size])
    result.extend(b"\0" * (size - len(result)))
    for number, page in frames[:committed]:
        budget.remaining()
        if number <= pages:
            result[(number - 1) * page_size : number * page_size] = page
    return bytes(result)


def _identity(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _snapshot(path, budget):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        return None, None
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_DATABASE:
            raise HistoryConflict("Antigravity preview requires a bounded regular file")
        chunks, size = [], 0
        while True:
            budget.remaining()
            chunk = os.read(fd, min(65536, MAX_DATABASE + 1 - size))
            if not chunk:
                break
            chunks.append(chunk)
            size += len(chunk)
            if size > MAX_DATABASE:
                raise HistoryConflict("Antigravity preview file exceeds limit")
        if _identity(before) != _identity(os.fstat(fd)):
            raise HistoryConflict("Antigravity preview file changed during read")
        return b"".join(chunks), _identity(before)
    finally:
        os.close(fd)


def read(path, budget):
    paths = (path, path.with_name(path.name + "-wal"), path.with_name(path.name + "-journal"))
    try:
        captured = [_snapshot(selected, budget) for selected in paths]
    except OSError as error:
        raise HistoryConflict("Antigravity preview source read failed") from error
    if captured[0][0] is None:
        raise HistoryConflict("Antigravity preview database disappeared")
    if captured[2][0]:
        raise HistoryConflict("Antigravity preview rollback journal is not supported")
    raw = overlay(captured[0][0], captured[1][0], budget)
    for selected, (_, identity) in zip(paths, captured, strict=True):
        budget.remaining()
        try:
            current = _identity(selected.lstat())
        except FileNotFoundError:
            current = None
        except OSError as error:
            raise HistoryConflict("Antigravity preview source check failed") from error
        if current != identity:
            raise HistoryConflict("Antigravity preview files changed during snapshot")
    return raw
