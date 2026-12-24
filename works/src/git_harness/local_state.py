"""One ignored session publication record and former native source locators."""

import math
from dataclasses import asdict
from pathlib import Path

from .errors import ExitCode, GitHarnessError
from .processes import ProcessIdentity


def unknown(message="local session state is incomplete or invalid"):
    return GitHarnessError("uncertain_owner", message, ExitCode.UNCERTAIN)


def owner(value):
    from .session import RuntimeOwner

    try:
        process = ProcessIdentity(**value["process"])
        result = RuntimeOwner(
            value["agent_id"], process, value.get("runtime_id", ""), value.get("generation", "")
        )
        if (
            not isinstance(result.agent_id, str)
            or not result.agent_id
            or type(process.pid) is not int
            or process.pid <= 0
            or type(process.created_at) not in {int, float}
            or not math.isfinite(process.created_at)
            or process.created_at <= 0
            or not isinstance(result.runtime_id, str)
        ):
            raise ValueError
        return result
    except (KeyError, TypeError, ValueError, OverflowError) as error:
        raise unknown() from error


def identity(value):
    try:
        result = ProcessIdentity(**value)
        if (
            type(result.pid) is not int
            or result.pid <= 0
            or type(result.created_at) not in {int, float}
            or not math.isfinite(result.created_at)
            or result.created_at <= 0
        ):
            raise ValueError
        return result
    except (KeyError, TypeError, ValueError, OverflowError) as error:
        raise unknown("local process identity is invalid") from error


def load(target):
    from .session import _read_json, same_registration, validate_registration

    path = target.runtime_directory / "owners.json"
    try:
        value = _read_json(path) if path.exists() else None
        if value is None or value.get("version") != 2:
            pending = target.runtime_directory / "activation-intent.json"
            if pending.exists() or pending.is_symlink():
                from .session import _digest, local_boot, process_alive

                intent = _read_json(pending)
                candidate = intent["enrollment"]
                key = candidate["owner"]["key"]
                if key["target"] != str(target.path.resolve()):
                    raise ValueError
                actual = _read_json(target.path) if target.path.exists() else None
                entries = value.get("entries", value) if value is not None else {}
                if not isinstance(entries, dict):
                    raise ValueError
                published = entries.get(_digest(actual)) if actual is not None else None
                committed = (
                    same_registration(actual, intent["descriptor"])
                    and isinstance(published, dict)
                    and isinstance(published.get("owner"), dict)
                    and published["owner"].get("agent_id")
                    == candidate["owner"]["agent_id"]
                    == actual["agent_id"]
                    and published["owner"].get("process") == key["process"]
                    and published.get("boot") == key["boot"]
                )
                if (
                    not committed
                    and key["boot"] == local_boot()
                    and process_alive(identity(key["process"])) is not False
                ):
                    raise unknown(
                        "unfinished legacy native publication may still be active; retained"
                    )
                # Preserve only the old source locator after positive process end.
                value = {
                    "entries": entries,
                    "enrollments": [
                        *(value.get("enrollments", []) if value is not None else []),
                        candidate,
                    ],
                }
            if value is None:
                return None
        if value.get("version") != 2:
            return value  # Read existing local bindings; never require old enrollment seals.
        if (
            value["target"] != str(target.path.resolve())
            or not isinstance(value["bindings"], list)
            or "current" not in value
            or (value["current"] is not None and not isinstance(value["current"], dict))
        ):
            raise ValueError
        for name in ("current", "previous"):
            record = value.get(name)
            if record is None:
                continue
            data = validate_registration(record["descriptor"])
            entry = record["entry"]
            if owner(entry["owner"]).agent_id != data["agent_id"]:
                raise ValueError
            if not isinstance(entry["boot"], str):
                raise ValueError
        for binding in value["bindings"]:
            native(target, binding)
        launch = value.get("launch")
        if launch is not None:
            if ("finalizing" in launch and type(launch["finalizing"]) is not bool) or (
                launch.get("finalizing") is True and launch.get("receipt") is None
            ):
                raise ValueError
            identity(launch["parent"])
            if not isinstance(launch["boot"], str):
                raise ValueError
            for name in ("child", "helper", "native_child"):
                if launch.get(name) is not None:
                    identity(launch[name])
            if launch.get("receipt") is not None:
                native(target, launch["receipt"])
        return value
    except (KeyError, TypeError, ValueError, OSError, GitHarnessError, RecursionError) as error:
        raise unknown() from error


def pairs(value):
    if value is None or value.get("version") != 2:
        return ()
    return tuple(value[name] for name in ("current", "previous") if value.get(name) is not None)


def native(target, value):
    """A locator is not evidence that its old process or endpoint is current."""
    from .session import NativeSession

    try:
        cwd = Path(value["launch_directory"])
        if not cwd.is_absolute() or str(cwd.resolve()) != str(cwd):
            raise ValueError
        if not all(
            isinstance(value.get(name), str) and value[name] for name in ("harness", "session_id")
        ):
            raise ValueError
        endpoints = value.get("endpoints", {})
        if not isinstance(endpoints, dict) or any(
            not isinstance(key, str) or not isinstance(item, str) for key, item in endpoints.items()
        ):
            raise ValueError
        for name in ("history_context", "runtime_context"):
            if value.get(name) is not None and (
                not isinstance(value[name], str) or not value[name] or "\0" in value[name]
            ):
                raise ValueError
        return NativeSession(
            value["harness"],
            value["session_id"],
            cwd,
            endpoints,
            owner=owner(value["owner"]) if value.get("owner") is not None else None,
            history_context=value.get("history_context"),
            runtime_context=value.get("runtime_context"),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise unknown() from error


def bindings(target, value):
    """Normalize existing origin data without importing activation machinery."""
    try:
        return _bindings(target, value)
    except (
        KeyError,
        TypeError,
        ValueError,
        AttributeError,
        OverflowError,
        RecursionError,
    ) as error:
        raise unknown("saved native source locator is invalid") from error


def _bindings(target, value):
    if value is None:
        return []
    if value.get("version") == 2:
        pending = pending_generation(target, value)
        result = [
            item
            for item in value["bindings"]
            if pending is None or generation(item.get("owner")) != pending
        ]
        if pending is not None and value.get("previous") is not None:
            for item in value["previous"]["entry"].get("bindings", []):
                native(target, item)
                if item not in result:
                    result.append(item)
        return result
    result = []
    entries = value.get("entries", value)
    if not isinstance(entries, dict):
        raise unknown()
    for entry in entries.values():
        if not isinstance(entry, dict):
            raise unknown()
        for name, context in entry.get("native_contexts", {}).items():
            data = context["descriptor"]
            result.append(
                {
                    "harness": name,
                    "session_id": data[name]["session_id"],
                    "launch_directory": context["launch_directory"],
                    "history_context": context["history_context"],
                    "owner": context["owner"],
                    "boot": context["boot"],
                    "endpoints": {
                        key: item for key, item in data[name].items() if key != "session_id"
                    },
                }
            )
    # Old OpenCode responders contain useful native origin/endpoint data, not authority.
    for item in value.get("enrollments", []):
        try:
            key, captured = item["owner"]["key"], item["owner"]
            if key["target"] != str(target.path.resolve()):
                raise ValueError
            result.append(
                {
                    "harness": key["harness"],
                    "session_id": key["session_id"],
                    "launch_directory": key["launch_directory"],
                    "boot": key["boot"],
                    "owner": {
                        "agent_id": captured["agent_id"],
                        "process": key["process"],
                        "runtime_id": captured["runtime_id"],
                    },
                    "runtime_context": item["responder"]["identity"],
                }
            )
        except (KeyError, TypeError, ValueError) as error:
            raise unknown("saved native source locator is invalid") from error
    for item in result:
        native(target, item)
    return result


def generation(value):
    """Legacy ephemeral labels distinguish only old local receipts, never successors."""
    if value is None:
        return None
    return value.get("generation") or "legacy:" + value["agent_id"]


def pending_generation(target, value):
    """An uncommitted candidate is not a published history/cleanup receipt."""
    from .session import _read_json, same_registration

    if value is None or value.get("version") != 2 or value.get("current") is None:
        return None
    actual = _read_json(target.path) if target.path.exists() else None
    current = value["current"]
    if not same_registration(current["descriptor"], actual):
        return generation(current["entry"]["owner"])
    return None


def publication(target, data, entry, previous, previous_entry, session):
    from .session import local_boot, process_descends, registration_identity, same_registration

    loaded = load(target)
    saved = bindings(target, loaded)
    binding = {
        "harness": session.harness,
        "session_id": session.session_id,
        "launch_directory": str(session.launch_directory.resolve()),
        "boot": local_boot(),
        "owner": entry["owner"] if entry is not None else None,
        "endpoints": dict(session.endpoints),
        "history_context": session.history_context,
        "runtime_context": session.runtime_context,
    }
    if entry is not None and (
        session.history_context is not None or session.runtime_context is not None
    ):
        # Retain older sources even when different native profiles reuse a SID.
        # Refresh this owner's locator or the exact same source, not every SID.
        old = [
            item
            for item in saved
            if (item["harness"], item["session_id"]) == (session.harness, session.session_id)
        ]
        if binding["history_context"] is None:
            contexts = {
                item["history_context"] for item in old if item.get("history_context") is not None
            }
            if len(contexts) == 1:
                binding["history_context"] = contexts.pop()
        saved = [
            item
            for item in saved
            if not (
                (item["harness"], item["session_id"]) == (session.harness, session.session_id)
                and generation(item.get("owner")) == generation(entry["owner"])
            )
        ]
        saved.append(binding)
    launch = loaded.get("launch") if loaded is not None and loaded.get("version") == 2 else None
    if (
        launch is not None
        and launch.get("receipt") is not None
        and generation(launch["receipt"].get("owner")) == pending_generation(target, loaded)
    ):
        launch = {**launch, "receipt": None}
    if (
        session.owner is not None
        and launch is not None
        and launch.get("receipt") is None
        and launch["boot"] == local_boot()
    ):
        actor = launch.get("helper") or launch.get("child")
        if (
            actor is not None
            and process_descends(session.owner.process, identity(actor))
            and launch["harness"] == session.harness
            and launch.get("session_id") in (None, session.session_id)
        ):
            launch = {**launch, "receipt": binding}
    return {
        "version": 2,
        "target": str(target.path.resolve()),
        "current": {"descriptor": registration_identity(data), "entry": entry}
        if entry is not None
        else None,
        "previous": {
            "descriptor": registration_identity(previous),
            "entry": {
                **{
                    key: previous_entry[key]
                    for key in ("boot", "owner", "launch_directory")
                    if key in previous_entry
                },
                # Retain this public pair's source while its replacement is
                # staged. It is visible only if the public replace failed.
                "bindings": [
                    item
                    for item in previous_entry.get("bindings", [])
                    if generation(item.get("owner")) == generation(previous_entry.get("owner"))
                ],
            },
        }
        if previous is not None
        and previous_entry is not None
        and not same_registration(previous, data)
        else None,
        "bindings": saved,
        "launch": launch,
    }


def launch_record(target):
    value = load(target)
    return value.get("launch") if value is not None and value.get("version") == 2 else None


def write_launch(target, launch):
    """Caller holds the target lock; update no public descriptor/history bytes."""
    from .session import _digest, _proofs, atomic_json, read_registration

    value = load(target)
    if value is None or value.get("version") != 2:
        descriptor = read_registration(target) if target.path.exists() else None
        entry = _proofs(target).get(_digest(descriptor)) if descriptor is not None else None
        value = {
            "version": 2,
            "target": str(target.path.resolve()),
            "current": {
                "descriptor": descriptor,
                "entry": {
                    key: entry[key] for key in ("boot", "owner", "launch_directory") if key in entry
                },
            }
            if entry is not None
            else None,
            "previous": None,
            "bindings": bindings(target, value),
        }
    value = {**value, "launch": launch}
    # Empty stale launch state carries no authority and need not create a file.
    if (
        value["current"] is None
        and launch is None
        and not value["bindings"]
        and value.get("previous") is None
    ):
        (target.runtime_directory / "owners.json").unlink(missing_ok=True)
        return
    atomic_json(target.runtime_directory / "owners.json", value)


def begin_helper(target, helper, harness, sid, timeout):
    from .session import (
        local_boot,
        mutation_lock,
        process_alive,
        read_registration,
        registered_owner,
    )

    with mutation_lock(target, timeout):
        launch = launch_record(target)
        if (
            launch is not None
            and launch.get("finalizing") is True
            and launch["boot"] == local_boot()
            and process_alive(identity(launch["parent"])) is not False
        ):
            raise unknown("original managed owner is still finalizing")
        if (
            launch is not None
            and launch["boot"] == local_boot()
            and (launch.get("helper") == asdict(helper) or launch.get("child") == asdict(helper))
        ):
            launch = {**launch, "helper": asdict(helper)}
        else:
            if launch is not None and launch["boot"] == local_boot():
                actors = [
                    identity(launch[name])
                    for name in ("native_child", "helper", "child")
                    if launch.get(name) is not None
                ]
                if not actors or any(process_alive(actor) is not False for actor in actors):
                    raise unknown("another owning launch is active or unknown")
            descriptor = read_registration(target) if target.path.exists() else None
            if descriptor is not None and registered_owner(target, descriptor)[1] is True:
                raise unknown("another native process is active")
            launch = {
                "boot": local_boot(),
                "parent": asdict(helper),
                "child": None,
                "helper": asdict(helper),
                "harness": harness,
                "session_id": sid,
                "previous": descriptor,
                "receipt": None,
            }
        write_launch(target, launch)


def helper_receipt(target, helper):
    from .session import local_boot

    launch = launch_record(target)
    if launch is None or launch["boot"] != local_boot() or launch.get("helper") != asdict(helper):
        raise unknown("owning helper association changed")
    captured = launch.get("receipt")
    if captured is None or generation(captured.get("owner")) == pending_generation(
        target, load(target)
    ):
        return None
    return native(target, captured)


def helper_child(target, helper, child, timeout):
    from .session import mutation_lock

    with mutation_lock(target, timeout):
        launch = launch_record(target)
        if (
            launch is None
            or launch.get("helper") != asdict(helper)
            or launch.get("finalizing") is True
        ):
            raise unknown("owning helper association changed before child capture")
        write_launch(target, {**launch, "native_child": asdict(child)})


def finish_helper(target, helper, timeout):
    from .session import mutation_lock

    with mutation_lock(target, timeout):
        launch = launch_record(target)
        if (
            launch is not None
            and launch.get("helper") == asdict(helper)
            and launch.get("finalizing") is not True
        ):
            write_launch(target, None)
