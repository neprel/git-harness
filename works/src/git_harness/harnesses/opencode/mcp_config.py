"""Edit only owned MCP fields, retaining native JSONC comments and user values."""

import json
import re

from ...configuration import FileEdit, invalid
from ...mcp_configuration import NAME, merge_server

TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*[\s\S]*?\*/|\s+|.', re.DOTALL)
DECODER = json.JSONDecoder()


def document(text):
    tokens = list(TOKEN.finditer(text))
    clean = list(text)
    for index, token in enumerate(tokens):
        value = token.group()
        comment = value.startswith(("//", "/*"))
        following = (
            next(
                (
                    m.group()
                    for m in tokens[index + 1 :]
                    if not m.group().isspace() and not m.group().startswith(("//", "/*"))
                ),
                "",
            )
            if value == ","
            else ""
        )
        if comment or (value == "," and following in {"}", "]"}):
            clean[token.start() : token.end()] = ["\n" if c == "\n" else " " for c in value]
    clean = "".join(clean)

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate key")
            result[key] = value
        return result

    def constant(_):
        raise ValueError("non-finite number")

    try:
        value = json.loads(clean, object_pairs_hook=pairs, parse_constant=constant)
        if not isinstance(value, dict):
            raise ValueError("object required")
    except (ValueError, RecursionError) as error:
        raise invalid("OpenCode local MCP configuration must be valid JSON/JSONC") from error
    return clean, value


def replace_field(text, path, value):
    clean, _ = document(text)
    position = len(clean) - len(clean.lstrip())
    for depth, key in enumerate(path):
        if clean[position] != "{":
            raise invalid("OpenCode MCP configuration requires nested objects")
        _, end = DECODER.raw_decode(clean, position)
        cursor = position + 1
        found = False
        while True:
            cursor += len(clean[cursor:]) - len(clean[cursor:].lstrip())
            if clean[cursor] == "}":
                break
            name, cursor = DECODER.raw_decode(clean, cursor)
            cursor += len(clean[cursor:]) - len(clean[cursor:].lstrip())
            assert clean[cursor] == ":"
            cursor += 1
            cursor += len(clean[cursor:]) - len(clean[cursor:].lstrip())
            _, finish = DECODER.raw_decode(clean, cursor)
            if name == key:
                if depth == len(path) - 1:
                    return text[:cursor] + json.dumps(value, ensure_ascii=False) + text[finish:]
                position = cursor
                found = True
                break
            cursor = finish
            cursor += len(clean[cursor:]) - len(clean[cursor:].lstrip())
            if clean[cursor] == ",":
                cursor += 1
        if found:
            continue
        nested = value
        for component in reversed(path[depth + 1 :]):
            nested = {component: nested}
        # Use original bytes to distinguish a retained trailing comma from an absent comma.
        previous = [
            m.group()
            for m in TOKEN.finditer(text[position : end - 1])
            if not m.group().isspace() and not m.group().startswith(("//", "/*"))
        ]
        separator = "" if previous[-1] in {"{", ","} else ","
        addition = (
            separator
            + "\n"
            + json.dumps(key)
            + ": "
            + json.dumps(nested, ensure_ascii=False)
            + "\n"
        )
        return text[: end - 1] + addition + text[end - 1 :]
    raise AssertionError("field path is empty")


def tools_edit(request):
    directory = request.config_directory / ".opencode"
    candidates = (
        directory / "opencode.jsonc",
        directory / "opencode.json",
        request.config_directory / "opencode.jsonc",
        request.config_directory / "opencode.json",
    )
    path = next(
        (p for p in candidates if p.exists() or p.is_symlink()), directory / "opencode.json"
    )

    def merge(text):
        text = text or "{}\n"
        _, value = document(text)
        mcp = value.get("mcp", {})
        if not isinstance(mcp, dict) or not isinstance(mcp.get("servers", {}), dict):
            raise invalid("OpenCode mcp.servers must be an object (V2 configuration)")
        servers = mcp.get("servers", {})
        if NAME in servers and not isinstance(servers[NAME], dict):
            raise invalid("OpenCode MCP name git-harness-tools must contain an object")
        current = servers.get(NAME)
        desired = merge_server(current, request, local=True)
        if current == desired:
            return text
        for key in ("type", "command", "cwd"):
            text = replace_field(text, ("mcp", "servers", NAME, key), desired[key])
        for key, value in desired["environment"].items():
            text = replace_field(text, ("mcp", "servers", NAME, "environment", key), value)
        document(text)
        return text

    return FileEdit.text(path, merge)
