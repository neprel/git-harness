"""Typed saved configuration; never runtime identity or replayable command lines."""

import math
from pathlib import Path

from .errors import ExitCode, GitHarnessError
from .validation import cron_expression, event_types, nonempty, timezone

COMMON = {"check_interval", "unavailable_timeout", "timeout", "message", "log_file"}
WATCHER = {"path", "ignore", "events", "debounce", "max_wait", "inactive_for"}
TIMER = {"cron", "every", "timezone"}


def invalid(message="saved trigger configuration is invalid"):
    return GitHarnessError("invalid_trigger_config", message, ExitCode.INVALID)


def _positive(value, *, zero=False):
    if (
        type(value) not in {int, float}
        or not math.isfinite(value)
        or value < 0
        or (not zero and value == 0)
    ):
        raise ValueError


def _path(value):
    nonempty(value).encode("utf-8")
    if Path(value).is_absolute():
        raise ValueError


def validate_definition(kind, value):
    """A closed schema disallows process proof, credentials and stored commands."""
    try:
        fields = WATCHER if kind == "watchers" else TIMER if kind == "timers" else None
        if fields is None or not isinstance(value, dict) or set(value) != COMMON | fields:
            raise ValueError
        for key in ("timeout", "check_interval"):
            _positive(value[key])
        if value["unavailable_timeout"] is not None:
            _positive(value["unavailable_timeout"], zero=True)
        if value["message"] is not None:
            nonempty(value["message"]).encode("utf-8")
        if value["log_file"] is not None:
            _path(value["log_file"])
        if kind == "watchers":
            for key in ("path", "ignore"):
                if not isinstance(value[key], list) or (key == "path" and not value[key]):
                    raise ValueError
                for path in value[key]:
                    _path(path)
            if not isinstance(value["events"], list) or not value["events"]:
                raise ValueError
            event_types(",".join(value["events"]))
            for key in ("debounce", "max_wait"):
                _positive(value[key])
            if value["inactive_for"] is not None:
                _positive(value["inactive_for"])
        else:
            if (value["cron"] is None) == (value["every"] is None):
                raise ValueError
            if value["cron"] is not None:
                cron_expression(value["cron"])
            if value["every"] is not None:
                _positive(value["every"])
            if value["timezone"] is not None:
                timezone(value["timezone"])
        return value
    except (ValueError, TypeError, AttributeError, KeyError, UnicodeError, OverflowError) as error:
        raise invalid() from error


def validate_definitions(value):
    if not isinstance(value, dict) or set(value) - {"watchers", "timers"}:
        raise invalid()
    for kind, definitions in value.items():
        if not isinstance(definitions, dict):
            raise invalid()
        for name, definition in definitions.items():
            try:
                nonempty(name).encode("utf-8")
            except (ValueError, TypeError, AttributeError, UnicodeError) as error:
                raise invalid() from error
            validate_definition(kind, definition)
    return value


def equivalent(kind, left, right):
    """Names/log destinations do not create distinct execution ownership."""
    from croniter import croniter

    def key(value):
        result = {k: v for k, v in value.items() if k != "log_file"}
        if kind == "timers" and result["cron"] is not None:
            fields, nth = croniter.expand(result["cron"])
            result["cron"] = fields, {str(k): sorted(v) for k, v in nth.items()}
        elif kind == "timers":
            result.pop("timezone")  # Intervals keep explicit config, but do not use a zone.
        return result

    return key(left) == key(right)


def same_definition(kind, left, right):
    validate_definition(kind, left)
    validate_definition(kind, right)
    return equivalent(kind, left, right) and left["log_file"] == right["log_file"]


def same_association(kind, left, right):
    return (
        isinstance(left, dict)
        and set(left) == {"name", "configuration"}
        and left["name"] == right["name"]
        and same_definition(kind, left["configuration"], right["configuration"])
    )


def require_definition(target, kind, definition):
    """Caller holds target lock; a delayed starter cannot revive removed config."""
    from .session import read_registration

    if not isinstance(definition, dict) or set(definition) != {"name", "configuration"}:
        raise invalid()
    validate_definition(kind, definition["configuration"])
    try:
        nonempty(definition["name"])
    except (ValueError, TypeError, AttributeError) as error:
        raise invalid() from error
    data = read_registration(target)
    current = data.get("triggers", {}).get(kind, {}).get(definition["name"])
    if current is None or not same_definition(kind, current, definition["configuration"]):
        raise GitHarnessError(
            "trigger_changed", "saved trigger changed before startup", ExitCode.CONFLICT
        )


def save(target, kind, name, configuration, owner, timeout, *, native=None):
    from .processes import _record, _worker_state, read_workers
    from .processes import _resource_owner as captured_owner
    from .session import (
        atomic_json,
        current_session,
        mutation_lock,
        process_alive,
        read_registration,
    )

    validate_definition(kind, configuration)
    nonempty(name)
    definition = {"name": name, "configuration": configuration}
    if native is None:
        from .harnesses import HARNESSES

        native = current_session(target, HARNESSES, timeout)
    from .processes import WorkerSpec, worker_is_current

    association = WorkerSpec(target, kind, owner, {}, (), native=native)
    with mutation_lock(target, timeout):
        data = read_registration(target)
        if not worker_is_current(association) or process_alive(owner.process) is not True:
            raise GitHarnessError(
                "owner_changed", "save requires the current live runtime", ExitCode.CONFLICT
            )
        groups = data.get("triggers", {})
        current = groups.get(kind, {})
        if name in current and not same_definition(kind, current[name], configuration):
            raise GitHarnessError(
                "trigger_conflict",
                "saved name has different configuration; remove it first",
                ExitCode.CONFLICT,
            )
        if any(
            other != name and equivalent(kind, value, configuration)
            for other, value in current.items()
        ):
            raise GitHarnessError(
                "trigger_conflict",
                "equivalent saved definition already has another name",
                ExitCode.CONFLICT,
            )
        if name not in current:
            atomic_json(
                target.path,
                {**data, "triggers": {**groups, kind: {**current, name: configuration}}},
            )
        try:
            for report in read_workers(target, kind):
                if report["status"] == "unknown":
                    raise GitHarnessError(
                        "uncertain_worker",
                        "worker identity is unknown; saved configuration retained",
                        ExitCode.UNCERTAIN,
                    )
                if report["status"] == "stale":
                    continue  # No active execution to reuse; worker() cleans stale records.
                record = _record(report, kind)
                try:
                    state = _worker_state(target, record)
                except (OSError, GitHarnessError, KeyError, ValueError):
                    if report.get("name") == name:
                        raise GitHarnessError(
                            "uncertain_worker",
                            "saved worker cannot be inspected",
                            ExitCode.UNCERTAIN,
                        ) from None
                    continue
                association = state.get("definition")
                if association is None:
                    continue
                if not isinstance(association, dict) or set(association) != {
                    "name",
                    "configuration",
                }:
                    raise GitHarnessError(
                        "uncertain_worker",
                        "saved worker association is invalid",
                        ExitCode.UNCERTAIN,
                    )
                if association["name"] != name:
                    continue
                if (
                    not same_association(kind, state["definition"], definition)
                    or captured_owner(state["owner"]).agent_id != owner.agent_id
                    or captured_owner(state["owner"]).process != owner.process
                    or state.get("recipient")
                    != {
                        "harness": native.harness,
                        "session_id": native.session_id,
                        "endpoints": {
                            key: value
                            for key, value in native.endpoints.items()
                            if key in {"socket", "url", "api_address"}
                        },
                    }
                ):
                    raise GitHarnessError(
                        "trigger_conflict",
                        "saved worker configuration or owner differs; reconcile it first",
                        ExitCode.CONFLICT,
                    )
                if report["status"] == "running":
                    return {"id": record.identifier, "record": record.public(), "duplicate": True}
        except (GitHarnessError, OSError) as error:
            code = error.code if isinstance(error, GitHarnessError) else "operation_failed"
            status = error.exit_code if isinstance(error, GitHarnessError) else ExitCode.FAILURE
            detail = (
                str(error) if isinstance(error, GitHarnessError) else "worker inspection failed"
            )
            raise GitHarnessError(
                code, "definition saved; worker startup not confirmed: " + detail, status
            ) from error

    return None


def remove(target, kind, name, timeout):
    """Stop exact associated UUIDs before deleting; never use a display-name selector."""
    from contextlib import ExitStack

    import psutil

    from .processes import _prepare_worker_stop, _record, _remove, _worker_state, read_workers
    from .runtime import Budget
    from .session import (
        atomic_json,
        local_boot,
        mutation_lock,
        read_registration,
        same_registration,
    )

    nonempty(name)
    budget = Budget(timeout)
    with ExitStack() as locks:
        locks.enter_context(mutation_lock(target, budget.remaining()))
        data = read_registration(target)
        groups = data.get("triggers", {})
        definitions = groups.get(kind, {})
        if name not in definitions:
            return False
        selected = []
        for report in read_workers(target, kind):
            if report["status"] == "unknown":
                raise GitHarnessError(
                    "uncertain_worker",
                    "worker identity is unknown; saved configuration retained",
                    ExitCode.UNCERTAIN,
                )
            record = _record(report, kind)
            try:
                state = _worker_state(target, record)
            except (OSError, GitHarnessError, KeyError, ValueError):
                if report.get("name") == name or report["status"] == "unknown":
                    raise GitHarnessError(
                        "uncertain_worker", "cannot identify saved worker", ExitCode.UNCERTAIN
                    ) from None
                continue
            association = state.get("definition")
            if association is None:
                continue
            if not isinstance(association, dict) or set(association) != {"name", "configuration"}:
                raise GitHarnessError(
                    "uncertain_worker", "saved worker association is invalid", ExitCode.UNCERTAIN
                )
            if association["name"] != name:
                continue
            if report["status"] == "stale":
                # Only a different boot proves absence before PID lookup.
                # Closed publication alone is not process exit or stale identity.
                if state.get("boot") not in {None, local_boot()}:
                    _remove(target, record)
                    continue
                try:
                    process = psutil.Process(record.pid)
                    if process.create_time() != record.created_at:
                        raise GitHarnessError(
                            "uncertain_worker",
                            "saved worker PID was reused; retained",
                            ExitCode.UNCERTAIN,
                        )
                    if process.status() in {psutil.STATUS_ZOMBIE, psutil.STATUS_DEAD}:
                        _remove(target, record)
                        continue
                except psutil.NoSuchProcess:
                    _remove(target, record)
                    continue
                except psutil.Error as error:
                    raise GitHarnessError(
                        "uncertain_worker", "saved worker process is unknown", ExitCode.UNCERTAIN
                    ) from error
            if (
                not same_definition(kind, state["definition"]["configuration"], definitions[name])
                or record.agent_id != data["agent_id"]
            ):
                raise GitHarnessError(
                    "owner_changed",
                    "saved worker does not match current definition/owner",
                    ExitCode.CONFLICT,
                )
            try:
                if psutil.Process(record.pid).create_time() != record.created_at:
                    raise GitHarnessError(
                        "uncertain_worker",
                        "saved worker PID was reused; retained",
                        ExitCode.UNCERTAIN,
                    )
            except psutil.NoSuchProcess:
                pass
            except psutil.Error as error:
                raise GitHarnessError(
                    "uncertain_worker", "saved worker process is unknown", ExitCode.UNCERTAIN
                ) from error
            selected.append(record.identifier)
        completions = []
        for identifier in selected:
            completions.append(
                _prepare_worker_stop(
                    target,
                    budget.remaining(),
                    **{"watcher" if kind == "watchers" else "timer": identifier},
                    agent_id=data["agent_id"],
                    _locked=True,
                )
            )
        if completions:
            locks.close()
            for complete in completions:
                complete()
            locks.enter_context(mutation_lock(target, budget.remaining()))
        # Existing stop preserves records on uncertainty; never delete through it.
        remaining = read_workers(target, kind)
        for report in remaining:
            if report["status"] == "unknown":
                raise GitHarnessError(
                    "uncertain_worker", "saved worker set is unknown", ExitCode.UNCERTAIN
                )
            record = _record(report, kind)
            association = _worker_state(target, record).get("definition")
            if report["id"] in selected or (
                isinstance(association, dict) and association.get("name") == name
            ):
                raise GitHarnessError(
                    "uncertain_worker", "saved worker appeared during removal", ExitCode.UNCERTAIN
                )
        latest = read_registration(target)
        latest_groups = latest.get("triggers", {})
        latest_definitions = latest_groups.get(kind, {})
        if not same_registration(latest, data) or latest_definitions.get(name) != definitions[name]:
            raise GitHarnessError(
                "trigger_changed",
                "configuration or owner changed during removal",
                ExitCode.CONFLICT,
            )
        updated = {key: value for key, value in latest_definitions.items() if key != name}
        new_groups = {**latest_groups, kind: updated}
        atomic_json(target.path, {**latest, "triggers": new_groups})
    return True


def definition_start(target, native, kind, name, configuration):
    """Typed installed worker invocation, never a stored command or new save."""
    from decimal import Decimal
    from types import SimpleNamespace

    from .invocation import installed_invocation
    from .processes import WorkerSpec

    def seconds(value):
        return format(Decimal(str(value)), "f") + "s"

    validate_definition(kind, configuration)
    invocation = installed_invocation()
    # CLI duration parsing always produces floats; match its execution hash
    # while retaining the original typed public definition unchanged.
    execution = {
        key: float(value) if type(value) in {int, float} else value
        for key, value in configuration.items()
    }
    arguments = [kind[:-1], f"--target={target.path}", f"--name={name}", "--save", "--quiet"]
    for key in ("timeout", "check_interval", "unavailable_timeout"):
        value = configuration[key]
        arguments.append(
            f"--{key.replace('_', '-')}=" + ("never" if value is None else seconds(value))
        )
    for key in ("message", "log_file"):
        if configuration[key] is not None:
            arguments.append(f"--{key.replace('_', '-')}={configuration[key]}")
    if kind == "watchers":
        from .commands.watcher import settings_from_definition

        settings = settings_from_definition(execution, native.launch_directory)
        for key in ("path", "ignore"):
            arguments.extend(f"--{key}={value}" for value in configuration[key])
        arguments.append("--events=" + ",".join(configuration["events"]))
        for key in ("debounce", "max_wait", "inactive_for"):
            if configuration[key] is not None:
                arguments.append(f"--{key.replace('_', '-')}=" + seconds(configuration[key]))
    else:
        from .timers import settings_from_args

        settings = settings_from_args(SimpleNamespace(**execution))
        if configuration["cron"] is not None:
            arguments.append("--cron=" + configuration["cron"])
        else:
            arguments.append("--every=" + seconds(configuration["every"]))
        if configuration["timezone"] is not None:
            arguments.append("--timezone=" + configuration["timezone"])
    definition = {"name": name, "configuration": configuration}
    spec = WorkerSpec(
        target,
        kind,
        native.owner,
        settings.configuration(),
        (*invocation, *arguments),
        name,
        definition,
        native,
    )
    log_file = (
        native.launch_directory / configuration["log_file"] if configuration["log_file"] else None
    )
    return spec, (*invocation[1:], *arguments), log_file


def restore(target, native, child, *, warning, created=None):
    """Reconcile once; worker bootstrap rechecks definitions and original owner."""
    from .processes import WorkerSpec, read_workers, start_background, worker_is_current
    from .session import read_registration

    definitions = read_registration(target).get("triggers", {})
    for kind, named in definitions.items():
        for name, configuration in named.items():
            if child.poll() is not None:
                return
            try:
                current = read_registration(target)
                if not worker_is_current(
                    WorkerSpec(target, kind, native.owner, {}, (), native=native)
                ):
                    return
                association = {"name": name, "configuration": configuration}
                require_definition(target, kind, association)
                reports = {kind: read_workers(target, kind)}
                state = summaries(
                    target, {**current, "triggers": {kind: {name: configuration}}}, reports
                )[kind][0]
                if state["status"] == "running":
                    continue
                if state["status"] == "unknown":
                    raise GitHarnessError(
                        "uncertain_worker", "worker identity is unknown", ExitCode.UNCERTAIN
                    )
                spec, arguments, log_file = definition_start(
                    target, native, kind, name, configuration
                )
                start_background(
                    spec,
                    arguments,
                    configuration["timeout"],
                    log_file=log_file,
                    cwd=native.launch_directory,
                    created=created,
                )
            except KeyboardInterrupt:
                return  # Native also received the terminal signal; never repeat starts.
            except (OSError, ValueError, GitHarnessError) as error:
                code = error.code if isinstance(error, GitHarnessError) else type(error).__name__
                warning(f"saved {kind} {name!r} restore failed ({code})")


def summaries(target, data, reports):
    """Read-only saved/execution association; no replay or liveness authority."""
    from .processes import _record, _worker_state
    from .processes import _resource_owner as captured_owner
    from .session import process_alive

    selected = data[data["harness"]]
    selected_endpoints = {
        key: value for key, value in selected.items() if key in {"socket", "url", "api_address"}
    }
    result = {}
    for kind, named in data.get("triggers", {}).items():
        result[kind] = []
        for name, configuration in named.items():
            unknown = any(report["status"] == "unknown" for report in reports[kind])
            identifiers = []
            for report in reports[kind]:
                if report["status"] != "running":
                    continue
                try:
                    state = _worker_state(target, _record(report, kind))
                    association = state.get("definition")
                    if association is None or association.get("name") != name:
                        continue
                    if (
                        same_association(
                            kind, association, {"name": name, "configuration": configuration}
                        )
                        and report.get("agent_id") == data["agent_id"]
                        and state.get("recipient")
                        == {
                            "harness": data["harness"],
                            "session_id": selected.get("session_id"),
                            "endpoints": selected_endpoints,
                        }
                        and process_alive(captured_owner(state["owner"]).process) is True
                    ):
                        identifiers.append(report["id"])
                    else:
                        unknown = True
                except (OSError, GitHarnessError, KeyError, ValueError, TypeError, AttributeError):
                    unknown = True
            result[kind].append(
                {
                    "name": name,
                    "status": "unknown" if unknown else "running" if identifiers else "not-running",
                    "worker_ids": identifiers,
                }
            )
    return result
