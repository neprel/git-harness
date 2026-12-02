"""Recover one isolated synthetic error via pinned format literals and its retained hash."""

import hashlib
import json
import sys
from pathlib import Path

from inspect_incoming_schema import PIN
from tools_fixture import TOOL_OUTPUT


def recover(path, digest, size):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    extra = size - len(TOOL_OUTPUT.encode())
    assert 0 <= extra <= 128
    found, candidates = [], 0
    for token in (b"%s", b"%v"):
        offset = 0
        while (position := raw.find(token, offset)) >= 0:
            offset = position + len(token)
            for before in range(extra + 1):
                after = extra - before
                prefix, suffix = (
                    raw[position - before : position],
                    raw[position + 2 : position + 2 + after],
                )
                if len(prefix) != before or len(suffix) != after:
                    continue
                context = prefix + suffix
                if b"error" not in context.lower() or any(b < 32 or b > 126 for b in context):
                    continue
                candidates += 1
                candidate = prefix + TOOL_OUTPUT.encode() + suffix
                if hashlib.sha256(candidate).hexdigest() == digest:
                    found.append(
                        {
                            "file_offset": hex(position - before),
                            "format": (prefix + token + suffix).decode(),
                            "synthetic_error": candidate.decode(),
                        }
                    )
    assert len(found) == 1
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "retained_error_sha256": digest,
        "retained_error_bytes": size,
        "public_literal_candidates": candidates,
        "matches": found,
    }


if __name__ == "__main__":
    print(json.dumps(recover(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])), indent=2))
