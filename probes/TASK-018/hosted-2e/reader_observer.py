"""Probe-only owned TTY metadata and raw syscall counts; no input changes."""

import importlib.util
import json
import os
import re
import stat
import time
from pathlib import Path

import psutil


def snapshot(scenario):
    """Read only identities already tracked by the ordinary controller."""
    until = time.monotonic() + 0.5
    tty = os.stat(f"/proc/{scenario.pane}/fd/0")
    assert stat.S_ISCHR(tty.st_mode)
    tty_identity = (tty.st_dev, tty.st_ino, tty.st_rdev)
    result = {"at_ns": time.time_ns(), "processes": [], "incomplete": False}
    assert len(scenario.known) <= 256
    for pid, birth in list(scenario.known.items()):
        if time.monotonic() >= until:
            result["incomplete"] = True
            break
        try:
            process = psutil.Process(pid)
            if process.create_time() != birth:
                continue
            threads = process.threads()
            descriptors = list(Path(f"/proc/{pid}/fd").iterdir())
            assert len(threads) <= 256 and len(descriptors) <= 256
            aliases, masters = [], []
            for path in descriptors:
                try:
                    info = path.stat()
                except FileNotFoundError:
                    continue  # A descriptor may close during a read-only census.
                if (info.st_dev, info.st_ino, info.st_rdev) == tty_identity:
                    aliases.append(int(path.name))
                # Linux ptmx descriptors identify their slave by tty-index.
                # Export only the exact matching descriptor number, never fdinfo.
                if stat.S_ISCHR(info.st_mode):
                    try:
                        with Path(f"/proc/{pid}/fdinfo/{path.name}").open() as stream:
                            raw = stream.read(4097)
                        assert len(raw) <= 4096
                    except FileNotFoundError:
                        continue
                    if re.search(rf"^tty-index:\s*{os.minor(tty.st_rdev)}$", raw, re.M):
                        masters.append(int(path.name))
            args = process.cmdline()
            role = "other-owned"
            if pid == scenario.pane:
                role = "core"
            elif any("from git_harness.harnesses.claude.launch import main" in arg for arg in args):
                role = "supervisor"
            elif any("from git_harness.harnesses.claude.hooks import main" in arg for arg in args):
                role = "hook"
            elif Path(process.exe()).name == "claude":
                role = "native-executable"
            elif masters:
                role = "pty-master-owner"
            assert process.create_time() == birth
            result["processes"].append({
                "pid": pid, "birth": birth, "role": role,
                "threads": sorted(t.id for t in threads),
                "tty_fds": sorted(aliases), "master_fds": sorted(masters),
            })
        except (FileNotFoundError, ProcessLookupError, psutil.NoSuchProcess):
            continue
    result["end_ns"] = time.time_ns()
    return result


def counts(raw, snapshots, start_ns, end_ns):
    """Count positive raw reads/writes on exact observed TTY descriptors only."""
    bindings = {}
    for sample in snapshots:
        for process in sample["processes"]:
            for thread in process["threads"]:
                entry = bindings.setdefault(thread, {"pid": process["pid"], "role": process["role"], "fds": set()})
                assert entry["pid"] == process["pid"]
                entry["fds"].update(process["tty_fds"] + process["master_fds"])
    pending, rows = {}, {}
    for line in raw.splitlines():
        match = re.match(r"\s*(\d+)\s+(\d+\.\d+)\s+(.+)", line)
        if not match:
            continue
        thread, stamp, call = int(match[1]), float(match[2]), match[3]
        if thread not in bindings:
            continue
        parsed = re.match(r"(readv?|writev?)\((0x[0-9a-f]+|\d+),", call)
        if parsed:
            operation, descriptor = parsed[1], int(parsed[2], 0)
            if "<unfinished ...>" in call:
                pending[thread] = (operation, descriptor, stamp)
                continue
        else:
            resumed = re.match(r"<\.\.\. (readv?|writev?) resumed>", call)
            previous = pending.pop(thread, None) if resumed else None
            if not previous or previous[0] != resumed[1]:
                continue
            operation, descriptor, _ = previous
        returned = re.search(r"= (0x[0-9a-f]+|\d+)\s*$", call)
        binding = bindings[thread]
        if not returned or descriptor not in binding["fds"] or not start_ns <= stamp * 1e9 <= end_ns:
            continue
        amount = int(returned[1], 0)
        if amount <= 0:
            continue
        key = (binding["pid"], binding["role"], operation, descriptor)
        row = rows.setdefault(key, {"pid": key[0], "role": key[1], "operation": operation, "fd": descriptor, "calls": 0, "bytes": 0})
        row["calls"] += 1
        row["bytes"] += amount
    return sorted(rows.values(), key=lambda row: (row["pid"], row["operation"], row["fd"]))


def controller():
    spec = importlib.util.spec_from_file_location("ordinary_current", "/workspace/works/tests/native/claude/controller.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    original_keys, original_cleanup = module.Scenario.keys, module.Scenario.cleanup
    observation = {"snapshots": [], "dispatches": []}

    def keys(self, label, *values):
        if label != "decline-optional-managed-mcp-server":
            return original_keys(self, label, *values)
        assert values == ("Enter",) and not observation["dispatches"]
        observation["snapshots"].append(snapshot(self))
        event = {"before_ns": time.time_ns()}
        observation["dispatches"].append(event)
        try:
            return original_keys(self, label, *values)
        finally:
            event["after_ns"] = time.time_ns()

    def cleanup(self):
        try:
            observation["failure_ns"] = time.time_ns()
            observation["snapshots"].append(snapshot(self))
        except Exception as error:
            observation["observer_error_type"] = type(error).__name__
        finally:
            try:
                original_cleanup(self)
            finally:
                (self.output / "reader-order.json").write_text(json.dumps(observation))

    module.Scenario.keys, module.Scenario.cleanup = keys, cleanup
    return module.main()


if __name__ == "__main__":
    raise SystemExit(controller())
