"""Official SDK transport with isolated installed-CLI execution, never live CLI I/O."""

import argparse
import asyncio
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import uuid
from contextlib import suppress
from dataclasses import replace
from pathlib import Path

from . import __version__
from .defaults import Environment
from .errors import ExitCode, GitHarnessError
from .invocation import installed_invocation

OPERATIONS = (
    "config",
    "prime",
    "init",
    "check",
    "message",
    "run",
    "sync",
    "watcher",
    "timer",
    "stop",
)
OUTPUT_LIMIT = 1024 * 1024
INSTRUCTIONS = (
    "Local trusted-user CLI operations. Admission is not inference completion. "
    "Cancellation/disconnect or lost output after possible message/import admission "
    "is uncertain: inspect existing check/recovery state; never retry or fall back blindly. "
    "Workers belong to their target native owner, not the MCP connection. "
    "Run creates a new private tmux window; an unconfirmed launch is not completion. "
    "Stop gc=true without an explicit tool target retains the CLI's system-wide GC scope."
)


def command_interfaces():
    """Describe existing parser actions; this is not another command registry."""
    from .cli import build_parser
    from .options import SelectHarness

    parser = build_parser()
    children = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction)).choices
    result = {}
    for name in OPERATIONS:
        child = children[name]
        actions = {
            a.dest: a for a in child._actions if a.dest != "help" and a.help != argparse.SUPPRESS
        }
        properties, required = {}, []
        for dest, action in actions.items():
            value = (
                {"type": "boolean"}
                if isinstance(action, (argparse._StoreTrueAction, argparse._StoreFalseAction))
                else {"type": "string", "minLength": 1, "pattern": r"^[^\x00]*$"}
            )
            if action.choices is not None:
                value["enum"] = list(action.choices)
            if isinstance(action, (argparse._AppendAction, SelectHarness)):
                value = {"type": "array", "items": value, "minItems": 1}
                if name == "watcher" and dest == "ignore":
                    value.pop("minItems")
            value["description"] = action.help or dest
            if action.default is not None:
                default = action.default
                if isinstance(default, tuple):
                    default = ",".join(default) if value["type"] == "string" else list(default)
                value["default"] = default
            properties[dest] = value
            if action.required:
                required.append(dest)
        if name == "message":
            required.append("message")  # Sent through the child's private stdin.
        if name in {"watcher", "timer"}:
            properties["background"]["default"] = True
            properties["background"]["description"] += "; MCP starts detached; false is unsupported"
        schema = {"type": "object", "properties": properties, "additionalProperties": False}
        if required:
            schema["required"] = required
        rules = []
        for group in child._mutually_exclusive_groups:
            names = [a.dest for a in group._group_actions if a.dest in actions]
            for i, left in enumerate(names):
                for right in names[i + 1 :]:
                    # False flags do not select a CLI option.
                    def selected(key, properties=properties):
                        return {
                            "required": [key],
                            **(
                                {"properties": {key: {"const": True}}}
                                if properties[key]["type"] == "boolean"
                                else {}
                            ),
                        }

                    rules.append({"not": {"allOf": [selected(left), selected(right)]}})
        if name in {"watcher", "timer"}:
            choices = ["remove", "path"] if name == "watcher" else ["remove", "cron", "every"]
            rules.append({"anyOf": [{"required": [key]} for key in choices]})
            rules.append(
                {
                    "if": {"required": ["save"], "properties": {"save": {"const": True}}},
                    "then": {"required": ["name"]},
                }
            )
            rules.append(
                {
                    "if": {"required": ["remove"]},
                    "then": {
                        "not": {
                            "anyOf": [
                                {"required": [key]}
                                for key in properties
                                if key not in {"remove", "target", "timeout", "verbose", "quiet"}
                            ]
                        }
                    },
                }
            )
        if rules:
            schema["allOf"] = rules
        result[name] = (child.description, schema, actions)
    return result


def operation_result(code, stdout="", stderr="", **details):
    return {"exit_code": int(code), "stdout": stdout, "stderr": stderr, **details}


class Facade:
    def __init__(self, directory, target, environment):
        self.directory = Path(directory).resolve()
        source = Path(target)
        self.target = str((source if source.is_absolute() else self.directory / source).resolve())
        self.environment = dict(environment)
        Environment.from_environ(self.environment)  # Invalid setup never starts serving.
        invocation = installed_invocation()
        self.invocation = (invocation[0], "-X", "utf8", *invocation[1:])
        self.interfaces = command_interfaces()
        for name, (_, schema, _) in self.interfaces.items():
            if "target" in schema["properties"]:
                if name == "stop":
                    schema["properties"]["target"].pop("default", None)
                    schema["properties"]["target"]["description"] += (
                        "; ordinary stop uses server default, unqualified gc is system-wide"
                    )
                else:
                    schema["properties"]["target"]["default"] = self.target
        self.tmux_name = "git-harness-mcp-" + uuid.uuid4().hex
        self.tmux_session = "run"
        self.tmux_used = False
        self.tmux_lock = asyncio.Lock()

    def arguments(self, name, values):
        arguments = [name]
        for key, value in values.items():
            action = self.interfaces[name][2][key]
            if name == "message" and key == "message":
                continue
            if isinstance(value, bool) and not value:
                continue
            flag = next((v for v in action.option_strings if v.startswith("--")), None)
            if flag is None:
                arguments.append(str(value))
            elif isinstance(value, bool):
                arguments.append(flag)
            else:
                arguments.extend(
                    flag + "=" + str(item)
                    for item in (value if isinstance(value, list) else [value])
                )
        if (
            name not in {"config", "prime"}
            and "target" not in values
            and not (name == "stop" and values.get("gc"))
        ):
            arguments.append("--target=" + self.target)
        if name in {"watcher", "timer"} and "remove" not in values and not values.get("background"):
            arguments.append("--background")
        return (*self.invocation, *arguments)

    async def call(self, name, values):
        from jsonschema import Draft202012Validator
        from mcp.shared.exceptions import MCPError
        from mcp.types import INVALID_PARAMS

        if name not in self.interfaces:
            raise MCPError(INVALID_PARAMS, "Unknown operational tool")
        if not isinstance(values, dict) or not Draft202012Validator(
            self.interfaces[name][1]
        ).is_valid(values):
            raise MCPError(INVALID_PARAMS, "Arguments do not match the tool schema")
        if name in {"watcher", "timer"} and values.get("background") is False:
            return operation_result(
                ExitCode.UNSUPPORTED,
                stderr="unsupported: MCP workers must detach; use CLI foreground mode",
            )
        arguments = self.arguments(name, values)
        if name == "run" and not values.get("print_only"):
            async with self.tmux_lock:
                return await self.run_window(arguments, values)
        text = values["message"] if name == "message" else ""
        try:
            incoming = text.encode("utf-8")
        except UnicodeError:
            return operation_result(
                ExitCode.INVALID,
                stderr="invalid_registration: message must contain valid UTF-8 text",
            )
        result = await self.execute(arguments, incoming)
        if name in {"check", "sync"} and values.get("json") and not result.get("output_truncated"):
            with suppress(ValueError):
                result["metadata"] = json.loads(result["stdout"])
        return result

    async def execute(self, arguments, incoming=b"", *, environment=None):
        import psutil

        process = None
        actor = None
        try:
            process = await asyncio.create_subprocess_exec(
                *arguments,
                cwd=self.directory,
                env=self.environment if environment is None else environment,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
            )

            with suppress(psutil.Error):
                actor = psutil.Process(process.pid)

            async def drain(stream):
                kept, total = bytearray(), 0
                while chunk := await stream.read(65536):
                    total += len(chunk)
                    kept.extend(chunk[: max(0, OUTPUT_LIMIT - len(kept))])
                return bytes(kept).decode("utf-8", errors="replace"), total > OUTPUT_LIMIT

            stdout = asyncio.create_task(drain(process.stdout))
            stderr = asyncio.create_task(drain(process.stderr))
            with suppress(BrokenPipeError, ConnectionResetError):
                process.stdin.write(incoming)
                await process.stdin.drain()
                process.stdin.close()
            await process.wait()
            out, err = await asyncio.gather(stdout, stderr)
            code = process.returncode if process.returncode >= 0 else 128 - process.returncode
            result = operation_result(code, out[0], err[0])
            if out[1] or err[1]:
                result.update(
                    output_truncated=True,
                    warning="Output incomplete; inspect state, do not retry an admitted operation",
                )
            return result
        except (OSError, UnicodeError):
            return operation_result(
                ExitCode.UNCERTAIN if process else ExitCode.FAILURE,
                stderr="operation_failed: CLI unavailable; inspect state before retry",
            )
        finally:
            if process is not None and process.returncode is None:
                # A captured Process checks birth again before group signals.
                # Never use a recycled/unknown PID as cleanup authority.
                def current_group():
                    try:
                        return (
                            actor is not None
                            and actor.is_running()
                            and os.getpgid(process.pid) == process.pid
                        )
                    except (OSError, psutil.Error):
                        return False

                if current_group():
                    with suppress(ProcessLookupError):
                        os.killpg(process.pid, signal.SIGTERM)
                    try:
                        await asyncio.shield(asyncio.wait_for(process.wait(), 1))
                    except (TimeoutError, asyncio.CancelledError):
                        if process.returncode is None and current_group():
                            with suppress(ProcessLookupError):
                                os.killpg(process.pid, signal.SIGKILL)
                        await asyncio.shield(process.wait())

    async def run_window(self, arguments, values):
        import psutil

        from .harnesses import HARNESSES
        from .harnesses.base import clean_environment

        binary = shutil.which("tmux", path=self.environment.get("PATH"))
        if binary is None:
            return operation_result(
                ExitCode.UNSUPPORTED,
                stderr="unsupported: tmux is required only for interactive run",
            )
        environment = clean_environment(HARNESSES, self.environment)
        environment.pop("TMUX", None)
        environment.pop("TMUX_PANE", None)
        prefix = (binary, "-L", self.tmux_name, "-f", os.devnull)
        existing = False
        if self.tmux_used:
            probe = await self.execute(
                (*prefix, "has-session", "-t", self.tmux_session), environment=environment
            )
            if probe["exit_code"] not in (0, 1):
                return operation_result(
                    ExitCode.UNCERTAIN,
                    stderr="uncertain: owned tmux context inspection failed; do not retry blindly",
                )
            existing = probe["exit_code"] == 0
        command = (
            ("new-window", "-t", self.tmux_session)
            if existing
            else ("new-session", "-s", self.tmux_session)
        )
        result = await self.execute(
            (
                *prefix,
                *command,
                "-d",
                "-P",
                "-F",
                "#{socket_path}\t#{session_id}\t#{window_id}\t#{pane_id}\t#{pane_pid}",
                "-c",
                str(self.directory),
                "--",
                *arguments,
            ),
            environment=environment,
        )
        self.tmux_used = True  # Never replay creation after lost/ambiguous output.
        if result["exit_code"] != 0:
            return operation_result(
                ExitCode.UNCERTAIN,
                stderr="uncertain: tmux launch unconfirmed; inspect owned context before retry",
                tmux_context=self.tmux_name,
            )
        try:
            socket, session, window, pane, pid = result["stdout"].strip().split("\t")
            import psutil

            from .processes import ProcessIdentity
            from .session import (
                current_session,
                process_alive,
                process_descends,
                read_registration,
                resolve_target,
                same_native_recipient,
                same_registration,
            )

            if (
                not Path(socket).is_absolute()
                or Path(socket).name != self.tmux_name
                or not re.fullmatch(r"\$\d+", session)
                or not re.fullmatch(r"@\d+", window)
                or not re.fullmatch(r"%\d+", pane)
            ):
                raise ValueError
            socket_info = Path(socket).lstat()
            if not stat.S_ISSOCK(socket_info.st_mode) or socket_info.st_uid != os.geteuid():
                raise ValueError
            observed = await self.execute(
                (
                    *prefix,
                    "display-message",
                    "-p",
                    "-t",
                    pane,
                    "#{socket_path}\t#{session_id}\t#{window_id}\t#{pane_id}\t#{pane_pid}",
                ),
                environment=environment,
            )
            if observed["exit_code"] != 0 or observed["stdout"].strip() != result["stdout"].strip():
                raise ValueError
            actor = psutil.Process(int(pid))
            identity = ProcessIdentity(actor.pid, actor.create_time())
            if process_alive(identity) is not True:
                raise ValueError
            target = resolve_target(
                values.get("target", self.target),
                self.directory,
                Environment.from_environ(self.environment),
            )
            confirmed = False
            try:
                data = read_registration(target)
                from .defaults import DEFAULTS
                from .harnesses.base import DiscoverRequest, DiscoverResult
                from .runtime import Budget
                from .validation import duration

                budget = Budget(duration(values.get("timeout", DEFAULTS.timeout)))
                current = await asyncio.to_thread(
                    current_session,
                    target,
                    HARNESSES,
                    budget.remaining(),
                    data=data,
                    environment=self.environment,
                )
                confirmed = current.owner is not None and process_descends(
                    current.owner.process,
                    identity,
                )
                adapter = HARNESSES.get(current.harness)
                if not confirmed and current.owner is not None and adapter is not None:
                    observed = await asyncio.to_thread(
                        adapter.discover,
                        DiscoverRequest(
                            target.launch_directory,
                            self.environment,
                            current.session_id,
                            current.endpoints,
                            history_context=current.history_context,
                            registration_path=target.path,
                            timeout=budget.remaining(),
                            launch_process=identity,
                        ),
                    )
                    if (
                        isinstance(observed, DiscoverResult)
                        and observed.frontend is not None
                        and observed.session.owner is not None
                    ):
                        candidate = replace(
                            observed.session,
                            owner=replace(observed.session.owner, agent_id=current.owner.agent_id),
                        )
                        confirmed = process_descends(observed.frontend, identity) and (
                            same_native_recipient(candidate, current)
                        )
                if not same_registration(read_registration(target), data):
                    confirmed = False
            except (OSError, ValueError, GitHarnessError):
                pass
            return operation_result(
                ExitCode.SUCCESS if confirmed else ExitCode.UNCERTAIN,
                stderr=""
                if confirmed
                else "starting: registration unconfirmed; inspect check, do not relaunch blindly",
                status="registered" if confirmed else "starting",
                socket=socket,
                session=session,
                window=window,
                pane=pane,
                attach_argv=[binary, "-S", socket, "attach-session", "-t", session],
            )
        except (ValueError, OSError, psutil.Error, GitHarnessError):
            return operation_result(
                ExitCode.UNCERTAIN,
                stderr="uncertain: window identity unconfirmed; do not relaunch blindly",
                tmux_context=self.tmux_name,
            )


async def serve(facade):
    from mcp import types
    from mcp.server import Server
    from mcp.server.stdio import stdio_server

    tools = [
        types.Tool(name=name, description=description, inputSchema=schema)
        for name, (description, schema, _) in facade.interfaces.items()
    ]

    async def listed(context, params):
        return types.ListToolsResult(tools=tools)

    async def called(context, params):
        result = await facade.call(params.name, params.arguments or {})
        return types.CallToolResult(
            content=[types.TextContent(type="text", text=json.dumps(result, ensure_ascii=False))],
            structuredContent=result,
            isError=result["exit_code"] != 0,
        )

    server = Server(
        "git-harness",
        version=__version__,
        instructions=INSTRUCTIONS,
        on_list_tools=listed,
        on_call_tool=called,
        get_tool_input_schema=lambda name: facade.interfaces.get(name, (None, None))[1],
    )
    async with stdio_server() as (incoming, outgoing):
        await server.run(incoming, outgoing, server.create_initialization_options())
