"""Pinned current-model TUI request path/Connect registration; read-only Native0.
Run from works/: PATH=/opt/homebrew/bin:$PATH uv run --locked python
../probes/TASK-026/inspect_configured_send.py ELF
"""

import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

from inspect_incoming_schema import descriptors

from git_harness.harnesses.antigravity.wire import fields, one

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
    request_type = 0xCF59B50
    assert name(types + struct.unpack("<i", read(request_type + 40, 4))[0]) == (
        "*language_server_go_proto.SendUserCascadeMessageRequest"
    )
    offsets = {}
    for i in range(pointer(request_type + 64)):
        f = pointer(request_type + 56) + 24 * i
        key = name(pointer(f))
        if key in {"CascadeId", "Items", "CascadeConfig", "CustomAgentSpec"}:
            offsets[key] = pointer(f + 16)
    assert offsets == {"CascadeId": 16, "Items": 32, "CascadeConfig": 176, "CustomAgentSpec": 184}
    status_offsets = {}
    for typ, expected, wanted in [
        (0xC96D7F0, "*types.StatusLineModelInfo", {"ID": 0, "DisplayName": 16}),
        (0xCF58E90, "*types.StatusLineData", {"Model": 80}),
    ]:
        assert name(types + struct.unpack("<i", read(typ + 40, 4))[0]) == expected
        found = {}
        for i in range(pointer(typ + 64)):
            field = pointer(typ + 56) + 24 * i
            key = name(pointer(field))
            if key in wanted:
                found[key] = pointer(field + 16)
        assert found == wanted
        status_offsets[expected] = found
    status_spans = {
        0xA934A74: "649445a9050400f9",  # same selected string ->ID length
        0xA934A90: "040000f9639045a9040c00f9",  # ID pointer +same string ->display length
        0xA934AC4: "030800f9802800f9",  # display pointer +StatusLineData.Model
    }
    for address, value in status_spans.items():
        assert read(address, len(bytes.fromhex(value))).hex() == value
    chosen = {}
    wanted = {
        "GetCascadeModelConfigDataRequest": (0x70D5B44, set()),
        "SendUserCascadeMessageRequest": (0x70D3B78, {1, 2, 5}),
        "SendUserCascadeMessageResponse": (0x70D42E5, set()),
    }
    for key, (offset, numbers) in wanted.items():
        matches = [item for item in descriptors(raw, key) if item[0] == offset]
        assert len(matches) == 1
        _, blob, parsed = matches[0]
        selected = []
        all_fields = []
        for n, k, v in parsed:
            if (n, k) != (2, 2):
                continue
            f = fields(v)
            number = one(f, 3, 0)
            all_fields.append(number)
            if number not in numbers:
                continue
            item = {"number": number, "name": one(f, 1, 2).decode(), "type": one(f, 5, 0)}
            t = one(f, 6, 2, required=False)
            if t:
                item["type_name"] = t.decode()
            selected.append(item)
        if not numbers:
            assert not all_fields
        chosen[key] = {
            "offset": hex(offset),
            "sha256": hashlib.sha256(blob).hexdigest(),
            "fields": selected,
        }
    assert (
        chosen["SendUserCascadeMessageRequest"]["fields"][-1]["type_name"]
        == ".exa.cortex_pb.CascadeConfig"
    )
    route = b"/exa.language_server_pb.LanguageServerService/GetCascadeModelConfigData"
    assert read(0x691E42E, len(route)) == route
    spans = {
        # HTTP mux registers the generated Connect handler.
        0xA5DB3C4: "cf5ae697",
        0xA5DB44C: "89605397",
        # Catalog closure + exact path -> NewUnaryHandler.
        0x9F852AC: "630e00f063c01591e4f74bf9031000a9",
        0x9F85380: (
            "c14cfeb021b81091e20880d2e30300aae40308aae5037fb2e60305aa00b200f0008029911ff50494"
        ),
        # TUI config result saved at sp68, agent spec at sp78.
        0x9BC9100: "54faff97e03700f9e13f00f9",
        # ConversationModel -> buildCascadeConfigInternal.
        0x9BC7A80: "0c150094e1ff4039250040d2e10b47a9e30300aae4031faae02f40f915010094",
        # Config/spec -> closure +20/+28; config reload -> sp58.
        0x9BC9360: "e23740f9e33f40f9e28f0da9",
        0x9BEE3CC: "418b41a9e10b05a9",
        0x9BEE428: "e52f40f9",
        # sp58 config -> Request+176, then backend send wrapper.
        0x9BEE474: "e41f40f904940aa9e41b40f9",
        0x9BEE498: "d26bff97",
        # Server forwards exact request Msg, awaits backend result, checks error.
        0xA56F5A4: "043c41f9e59340f9a30040f9e00301aae10b51a980003fd6e04300f9",
        0xA56F604: "a10200b5",
        0xA56F640: "1ffc00a9e1031faae2031faafdfb7fa9",
        0xA56F658: "e00301aae10302aa68faff97e20301aae10300aae0031faafdfb7fa9ff030491c0035fd6",
        # ConversationModel checks per-conversation map, else current override.
        0x9BCCF54: "045840f9402601f000801691e30302aae20301aae10304aa113b679761010036",
        0x9BCCF9C: "e03740f9002840f9",
    }
    for address, expected in spans.items():
        assert read(address, len(bytes.fromhex(expected))).hex() == expected
    source = Path(__file__).with_name("inspect_agentapi.go").read_text()
    start = source.index("for _, pc := range []uint64{")
    end = source.index("} {", start)
    pcs = [0x9F71F00, 0x7AB3670, 0xA0C2820, 0x9BC7A50, 0x9BCCEB0, 0x9BC7EF0, 0x9BC93E0, 0xA56E000]
    source = (
        source[:start]
        + "for _, pc := range []uint64{"
        + ",".join(hex(v) for v in pcs)
        + "} {"
        + source[end + 3 :]
    )
    with tempfile.TemporaryDirectory(prefix="task026-configured-send-") as directory:
        program = Path(directory) / "main.go"
        program.write_text(source)
        result = subprocess.run(
            ["go", "run", str(program), str(path)], capture_output=True, check=True, timeout=30
        )
    calls = json.loads(result.stdout)["call_targets"]
    suffixes = [
        ".NewLanguageServerServiceHandler",
        ".Handle",
        ".NewUnaryHandler",
        ".buildCascadeConfigAndAgentSpec",
        ".ConversationModel",
        ".buildCascadeConfigInternal",
        ".sendUserCascadeMessage",
        ".asConnectError",
    ]
    for item, suffix in zip(calls, suffixes, strict=True):
        assert item["function"].split("[")[0].endswith(suffix), item
        item["function"] = item["function"].split("[")[0]
    return {
        "artifact_sha256": PIN,
        "native_executions": 0,
        "scoped_descriptors": chosen,
        "request_type_offsets": offsets,
        "catalog_route": route.decode(),
        "status_model_type_offsets": status_offsets,
        "status_label_branch_instructions": {hex(a): v for a, v in status_spans.items()},
        "call_targets": calls,
        "sparse_instructions": {hex(a): v for a, v in spans.items()},
        "finding": (
            "normal TUI passes current backend-selected model config in request field5; "
            "server returns empty success only after backend call without error"
        ),
        "limits": (
            "source path only; no live Connect/catalog/config/send acceptance; "
            "empty success has no native recipient/content echo"
        ),
    }


if __name__ == "__main__":
    print(json.dumps(inspect(Path(sys.argv[1])), indent=2))
