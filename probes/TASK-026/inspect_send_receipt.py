"""Pinned ELF data-only proof of send receipt's recipient/content echo.

Run from works/: uv run --locked python ../probes/TASK-026/inspect_send_receipt.py ELF
Uses the existing Go metadata inspector with two selected symbol queries. Emits
only names/offsets and sparse instructions, never executes Native or exports code bodies.
"""

import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

PIN = "30fad8ef4f3c725f52933c111aaea17c601b9a775873369a6c08ed472cd36b64"


def inspect(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == PIN
    phoff, shoff = struct.unpack_from("<QQ", raw, 32)
    phsize, phnum, shsize, shnum, shstr = struct.unpack_from("<HHHHH", raw, 54)
    sections = [struct.unpack_from("<IIQQQQIIQQ", raw, shoff + i * shsize) for i in range(shnum)]
    strings = sections[shstr]
    names = raw[strings[4] : strings[4] + strings[5]]
    section = {names[s[0] :].split(b"\0", 1)[0].decode(): s for s in sections}
    segments = [struct.unpack_from("<IIQQQQQQ", raw, phoff + i * phsize) for i in range(phnum)]

    def read(address, size):
        for segment in segments:
            if (
                segment[0] == 1
                and segment[3] <= address
                and address + size <= segment[3] + segment[5]
            ):
                start = segment[2] + address - segment[3]
                return raw[start : start + size]
        raise ValueError("unmapped ELF range")

    relocations = {}
    relocation = section[".rela.dyn"]
    for offset in range(relocation[4], relocation[4] + relocation[5], 24):
        address, kind, addend = struct.unpack_from("<QQq", raw, offset)
        if kind & 0xFFFFFFFF == 1027:
            relocations[address] = addend

    def pointer(address):
        return relocations.get(address, struct.unpack("<Q", read(address, 8))[0])

    def name(address):
        data = read(address, 150)
        offset, size, shift = 1, 0, 0
        while data[offset] & 128:
            size |= (data[offset] & 127) << shift
            shift += 7
            offset += 1
        size |= data[offset] << shift
        return data[offset + 1 : offset + 1 + size].decode()

    types = pointer(section[".go.module"][3] + 0x128)
    event_type = 0xCB855F8
    type_name = name(types + struct.unpack("<i", read(event_type + 40, 4))[0])
    assert type_name == "*cortex_go_proto.SendMessageEvent"
    fields = {}
    for index in range(pointer(event_type + 64)):
        field = pointer(event_type + 56) + index * 24
        fields[name(pointer(field))] = pointer(field + 16)
    assert fields["RecipientId"] == 8 and fields["Content"] == 24
    assert read(0x7213B40, 1) == b" "

    # Selected dataflow only: parsed first positional recipient, joined remaining
    # args, and the success event's stores of those same saved string pairs.
    spans = {
        0x97166F8: "c82440a9e92b00f9e86700f9",  # args[0] ->sp50/c8
        0x9716720: "d0b67e97",  # BL strings.Join
        0x9716754: "e12f00f9e09300f9",  # joined string ->sp58/120
        0x9716898: "e32b40f9030800f9",  # recipient length ->event+16
        0x97168AC: "e3af40f9e56740f9e69340f9",  # reload recipient/content pointers
        0x97168D8: "050400f9e42f40f9069001a9",  # recipient+8/content+24,32
    }
    for address, expected in spans.items():
        assert read(address, len(bytes.fromhex(expected))).hex() == expected

    source = Path(__file__).with_name("inspect_agentapi.go").read_text()
    start = source.index("for _, pc := range []uint64{")
    end = source.index("} {", start)
    source = (
        source[:start] + "for _, pc := range []uint64{0x76c4260, 0x97163f0} {" + source[end + 3 :]
    )
    with tempfile.TemporaryDirectory(prefix="task026-receipt-metadata-") as directory:
        program = Path(directory) / "main.go"
        program.write_text(source)
        result = subprocess.run(
            ["go", "run", str(program), str(path)], capture_output=True, check=True, timeout=30
        )
    targets = json.loads(result.stdout)["call_targets"]
    assert targets[0]["function"] == "strings.Join"
    assert targets[1]["function"].endswith("(*sendMessageHandler).Execute")
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "call_targets": targets,
        "event_type": {"address": hex(event_type), "name": type_name, "fields": fields},
        "join_separator": " ",
        "sparse_instructions": {hex(address): value for address, value in spans.items()},
        "finding": "success receipt echoes parsed recipient and joined remaining arguments",
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
