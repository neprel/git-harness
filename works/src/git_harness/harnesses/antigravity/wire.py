"""Bounded protobuf subset adapted from session-migrate antigravity.py.

Revision fefb719088dc0157b16f071065daa30434a0b980, copyright(c)2026 xhluca,
MIT; see THIRD_PARTY_NOTICES.md. Changes: shared errors, immutable tuples,
canonical unsigned64 integers and no private field interpretation.
"""

from ...history import HistoryConflict

MAX_VALUE = 64 * 1024 * 1024
MAX_FIELDS = 100_000


def varint(value: int) -> bytes:
    if type(value) is not int or not 0 <= value < 1 << 64:
        raise HistoryConflict("Antigravity protobuf integer is invalid")
    output = bytearray()
    while value >= 128:
        output.append((value & 127) | 128)
        value >>= 7
    output.append(value)
    return bytes(output)


def fields(data: bytes) -> tuple[tuple[int, int, int | bytes], ...]:
    if not isinstance(data, bytes) or len(data) > MAX_VALUE:
        raise HistoryConflict("Antigravity protobuf size is invalid")
    offset = 0

    def integer():
        nonlocal offset
        start, value = offset, 0
        for shift in range(0, 70, 7):
            if offset == len(data):
                break
            byte = data[offset]
            offset += 1
            value |= (byte & 127) << shift
            if byte < 128:
                if value >= 1 << 64 or data[start:offset] != varint(value):
                    break
                return value
        raise HistoryConflict("Antigravity protobuf integer is truncated or noncanonical")

    output = []
    while offset < len(data):
        if len(output) == MAX_FIELDS:
            raise HistoryConflict("Antigravity protobuf has too many fields")
        tag = integer()
        number, kind = tag >> 3, tag & 7
        if not 1 <= number < 1 << 29 or kind not in (0, 1, 2, 5):
            raise HistoryConflict("Antigravity protobuf field is unsupported")
        if kind == 0:
            value = integer()
        else:
            size = integer() if kind == 2 else (8 if kind == 1 else 4)
            if size > MAX_VALUE or offset + size > len(data):
                raise HistoryConflict("Antigravity protobuf field is truncated")
            value = data[offset : offset + size]
            offset += size
        output.append((number, kind, value))
    return tuple(output)


def one(items, number: int, kind: int, *, required=True):
    matches = [value for field, wire, value in items if field == number and wire == kind]
    if len(matches) > 1 or any(field == number and wire != kind for field, wire, _ in items):
        raise HistoryConflict("Antigravity protobuf singular field is ambiguous")
    if not matches:
        if required:
            raise HistoryConflict("Antigravity protobuf required field is absent")
        return None
    return matches[0]


def integer_field(number: int, value: int) -> bytes:
    return varint(number << 3) + varint(value)


def bytes_field(number: int, value: bytes) -> bytes:
    if not isinstance(value, bytes) or len(value) > MAX_VALUE:
        raise HistoryConflict("Antigravity protobuf bytes are invalid")
    return varint(number << 3 | 2) + varint(len(value)) + value


def text_field(number: int, value: str) -> bytes:
    try:
        if not isinstance(value, str) or "\0" in value:
            raise ValueError
        return bytes_field(number, value.encode("utf-8"))
    except (ValueError, UnicodeError) as error:
        raise HistoryConflict("Antigravity protobuf text is invalid") from error
