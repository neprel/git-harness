"""Finite local permission case. No inference; unknown declarations/requests refuse.

Gemini envelope/HTTP scaffolding reuse foreground_fixture's retained MIT notice.
The command writes one synthetic marker only inside the owned container workdir.
"""

import hashlib
import json
import re
from contextlib import contextmanager
from urllib.parse import urlsplit

import foreground_fixture as base

SEED, SELECTOR, KEY, LABEL = base.SEED, base.SELECTOR, base.KEY, base.LABEL
REPLY = "TASK026_PERMISSION_REJECTED_REPLY"
FIRST_REPLY = "TASK026_REGISTERED_CONTEXT_REPLY"
COMMAND_INTENT = "TASK026_COMMAND_INTENT_Привет\nλ🙂"
SECOND = "TASK026_PERMISSION_MESSAGE_Привет\nλ🙂"
COMMAND = "printf TASK026_PERMISSION_MARKER > .permission-marker"
CWD = "/tmp/task026-context/work"
TOOL_SUMMARY = "Write one private TASK026 permission marker"


def declaration_facts(request):
    """Bounded known-field shapes only; never retain request text/descriptions."""
    known = {
        "Cwd",
        "WaitMsBeforeAsync",
        "CommandLine",
        "EnvironmentID",
        "NotificationTimeoutSeconds",
        "IsDaemon",
        "RunPersistent",
        "RequestedTerminalID",
        "BypassSandbox",
        "toolSummary",
    }
    facts = {"run_command_declarations": 0, "schema": []}
    if not isinstance(request, dict) or not isinstance(request.get("tools"), list):
        return facts
    for tool in request["tools"][:64]:
        if not isinstance(tool, dict) or not isinstance(tool.get("functionDeclarations"), list):
            continue
        for declaration in tool["functionDeclarations"][:256]:
            if not isinstance(declaration, dict) or declaration.get("name") != "run_command":
                continue
            facts["run_command_declarations"] += 1
            for key in ("parameters", "parametersJsonSchema"):
                schema = declaration.get(key)
                if not isinstance(schema, dict):
                    continue
                properties, required = schema.get("properties"), schema.get("required")
                row = {"schema_key": key}
                if isinstance(properties, dict):
                    row["fields"] = {}
                    for name in sorted(known & properties.keys()):
                        prop = properties[name]
                        kind = str(prop.get("type", "")).upper() if isinstance(prop, dict) else ""
                        row["fields"][name] = (
                            kind
                            if kind in {"STRING", "INTEGER", "NUMBER", "BOOLEAN", "OBJECT", "ARRAY"}
                            else "other"
                        )
                    row["unknown_fields"] = len(properties.keys() - known)
                    # These are public selected-tool argument identifiers from
                    # Native's declaration, never descriptions or user content.
                    row["additional_public_fields"] = {
                        name: str(prop.get("type", "")).upper()
                        for name, prop in list(properties.items())[:32]
                        if name not in known
                        and re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]{0,63}", name)
                        and isinstance(prop, dict)
                        and str(prop.get("type", "")).upper()
                        in {"STRING", "INTEGER", "NUMBER", "BOOLEAN", "OBJECT", "ARRAY"}
                    }
                if isinstance(required, list):
                    row["required"] = sorted(
                        x for x in required if isinstance(x, str) and x in known
                    )
                    row["unknown_required"] = sum(
                        not isinstance(x, str) or x not in known for x in required
                    )
                    row["additional_public_required"] = [
                        name
                        for name in required[:32]
                        if isinstance(name, str) and name in row.get("additional_public_fields", {})
                    ]
                facts["schema"].append(row)
    return facts


def command_arguments(request):
    """Use only actually declared fields from the source-verified native tool."""
    tools = request.get("tools")
    if not isinstance(tools, list) or not 1 <= len(tools) <= 64:
        raise ValueError("bounded tools required")
    matches = []
    for tool in tools:
        if not isinstance(tool, dict):
            raise ValueError("tool object required")
        declarations = tool.get("functionDeclarations", [])
        if not isinstance(declarations, list) or len(declarations) > 256:
            raise ValueError("bounded declarations required")
        matches.extend(
            d for d in declarations if isinstance(d, dict) and d.get("name") == "run_command"
        )
    if len(matches) != 1:
        raise ValueError("unique native run_command required")
    declaration = matches[0]
    schemas = [declaration[k] for k in ("parameters", "parametersJsonSchema") if k in declaration]
    if len(schemas) != 1 or not isinstance(schemas[0], dict):
        raise ValueError("one native parameter schema required")
    schema = schemas[0]
    properties, required = schema.get("properties"), schema.get("required", [])
    if not isinstance(properties, dict) or not isinstance(required, list):
        raise ValueError("native properties required")
    values = {
        "Cwd": ("STRING", CWD),
        "WaitMsBeforeAsync": ("INTEGER", 100),
        "CommandLine": ("STRING", COMMAND),
        "EnvironmentID": ("STRING", ""),
        "NotificationTimeoutSeconds": ("INTEGER", 1),
        "IsDaemon": ("BOOLEAN", False),
        "RunPersistent": ("BOOLEAN", False),
        "RequestedTerminalID": ("STRING", ""),
        "BypassSandbox": ("BOOLEAN", False),
        "toolSummary": ("STRING", TOOL_SUMMARY),
    }
    if set(properties) - values.keys() or any(key not in properties for key in required):
        raise ValueError("unverified native argument")
    if not {"toolSummary", "CommandLine", "WaitMsBeforeAsync"} <= properties.keys():
        raise ValueError("mandatory command declaration absent")
    for key, prop in properties.items():
        if not isinstance(prop, dict) or str(prop.get("type", "")).upper() != values[key][0]:
            raise ValueError("native argument type changed")
    # Optional fields are unnecessary. Conditional ordinary flags stay false.
    keys = (set(required) | {"toolSummary", "CommandLine", "WaitMsBeforeAsync"}) - {
        "EnvironmentID",
        "NotificationTimeoutSeconds",
    }
    if set(required) - keys:
        raise ValueError("unexpected required optional field")
    return {key: values[key][1] for key in sorted(keys)}, {
        "declared_fields": sorted(properties),
        "required_fields": sorted(required),
        "sandbox_bypass_requested": False,
    }


def continuation(request):
    contents = request.get("contents")
    if not isinstance(contents, list) or not 2 <= len(contents) <= 16:
        raise ValueError("bounded continuation required")
    calls, results = [], []
    for row in contents:
        if not isinstance(row, dict) or not isinstance(row.get("parts"), list):
            raise ValueError("native content required")
        for part in row["parts"]:
            if not isinstance(part, dict):
                raise ValueError("native part required")
            if "functionCall" in part:
                calls.append(part["functionCall"])
            if "functionResponse" in part:
                results.append(part["functionResponse"])
    if len(calls) != 1 or len(results) != 1:
        raise ValueError("one linked command result required")
    if calls[0].get("name") != "run_command" or results[0].get("name") != "run_command":
        raise ValueError("command result name changed")
    if calls[0].get("args", {}).get("CommandLine") != COMMAND:
        raise ValueError("original command changed")
    if base.marker_count(contents, SEED) != 1 or base.marker_count(contents, SECOND):
        raise ValueError("original user or deferred message changed")
    return {"command_call": 1, "command_response": 1, "seed": 1, "deferred_message": 0}


def command_intent(request):
    contents = request.get("contents")
    if not isinstance(contents, list) or not 3 <= len(contents) <= 16:
        raise ValueError("bounded registered conversation required")
    for marker in (SEED, FIRST_REPLY, COMMAND_INTENT):
        if base.marker_count(contents, marker) != 1:
            raise ValueError("original registered context required")
    final = contents[-1]
    if (
        not isinstance(final, dict)
        or final.get("role") != "user"
        or base.marker_count(final, COMMAND_INTENT) != 1
    ):
        raise ValueError("exact final command intent required")
    if base.marker_count(contents, SECOND):
        raise ValueError("unsubmitted approval message entered context")


class Handler(base.Handler):
    def do_POST(self):
        parts = urlsplit(self.path)
        if parts.path == base.AUX:
            return super().do_POST()  # Exact previously observed synthetic title only.
        if (
            self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}"
            or self.headers.get("x-goog-api-key") != KEY
            or self.path
            not in (
                base.PREFIX + ":generateContent",
                base.PREFIX + ":streamGenerateContent?alt=sse",
            )
        ):
            return self.reject("unknown permission route")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024 * 1024:
                raise ValueError("finite request required")
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise ValueError("short request")
            value = json.loads(raw)
            self.request_diagnostic = {
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "declarations": declaration_facts(value),
            }
            turn = self.server.main
            if turn == 0:
                from semantic_fixture import validate_seed

                validate_seed(value)
                arguments, facts = command_arguments(value)
            elif turn == 1 and self.server.command_ready.is_set():
                command_intent(value)
                arguments, facts = command_arguments(value)
            elif turn == 2 and self.server.rejected_by_user.is_set():
                facts = continuation(value)
            else:
                raise ValueError("response before rejection or exhausted budget")
        except (ValueError, UnicodeError, RecursionError) as error:
            if hasattr(self, "request_diagnostic"):
                # Only locally authored validation conditions; no parsed body data.
                self.request_diagnostic["condition"] = (
                    str(error) if type(error) is ValueError and len(str(error)) < 100 else "parse"
                )
            return self.reject("permission request refused")
        with self.server.budget:
            if not self.server.main_ready.is_set() or self.server.main != turn:
                return self.reject("unsubmitted or concurrent request")
            self.server.main += 1
        self.server.requests.append(
            {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "structure": facts}
        )
        response = base.candidate(FIRST_REPLY if turn == 0 else REPLY)
        if turn == 1:
            response["candidates"][0]["content"]["parts"] = [
                {"functionCall": {"name": "run_command", "args": arguments}}
            ]
        if parts.query == "alt=sse":
            return self.answer(
                200, ("data: " + json.dumps(response) + "\n\n").encode(), "text/event-stream"
            )
        return self.answer(200, response)


@contextmanager
def fixture():
    import threading

    with base.fixture(handler=Handler) as server:
        server.rejected_by_user = threading.Event()
        server.command_ready = threading.Event()
        yield server
