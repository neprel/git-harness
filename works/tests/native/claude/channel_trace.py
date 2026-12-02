"""Content-free actual hook/process order, including split exit_group syscalls."""

import re
from decimal import Decimal


def trace_rows(raw):
    rows = []
    for line in raw.splitlines():
        match = re.match(r"\s*(\d+)\s+(\d+\.\d+)\s+(.+)", line)
        if match:
            rows.append((int(match[1]), Decimal(match[2]), match[3]))
    return rows


def exit_zero(rows, pid, *, confirmed_status):
    """Bind zero exit arguments to a resume or terminal row and independent status."""
    assert confirmed_status == 0
    for who, stamp, call in rows:
        if who != pid:
            continue
        if "exit_group(0)" in call:
            return stamp, "complete zero argument plus independent exit status"
        if re.search(r"exit_group\(0\s+<unfinished \.\.\.>", call):
            if any(
                who2 == pid and stamp2 > stamp and "<... exit_group resumed>" in call2
                for who2, stamp2, call2 in rows
            ):
                return stamp, "split zero argument/resumed plus independent exit status"
            terminal = next(
                (
                    stamp2
                    for who2, stamp2, call2 in rows
                    if who2 == pid and stamp2 > stamp and call2 == "+++ exited with 0 +++"
                ),
                None,
            )
            assert terminal is not None
            return terminal, "split zero argument/terminal plus independent exit status"
    raise AssertionError("no positively observed zero exit argument")


def wait_child_zero(rows, parent, child):
    """Bind a complete or split zero wait result to the exact parent and child."""
    prefix = f"wait4({child},"
    returned_child = re.compile(rf"= {child}$")
    for index, (pid, stamp, call) in enumerate(rows):
        if pid != parent or not call.startswith(prefix):
            continue
        if "<unfinished ...>" in call:
            for other, resumed_stamp, resumed in rows[index + 1 :]:
                if other == parent and resumed.startswith("<... wait4 resumed>"):
                    assert "WEXITSTATUS(s) == 0" in call + resumed
                    assert returned_child.search(resumed)
                    assert resumed_stamp > stamp
                    return resumed_stamp
            raise AssertionError("no matching parent wait resume")
        if "WEXITSTATUS(s) == 0" in call and returned_child.search(call):
            return stamp
    raise AssertionError("no positively observed exact-child zero wait")


def kill_term_zero(rows, sender, target, *, sender_exit):
    """Bind SIGTERM's zero result to its exact sender, target and pending call."""
    complete = next(
        (
            stamp
            for pid, stamp, call in rows
            if pid == sender and f"kill({target}, SIGTERM) = 0" in call
        ),
        None,
    )
    if complete is not None:
        return complete
    for index, (pid, stamp, call) in enumerate(rows):
        if pid != sender or not re.fullmatch(
            rf"kill\({target}, SIGTERM\s+<unfinished \.\.\.>", call
        ):
            continue
        for other, resumed_stamp, resumed in rows[index + 1 :]:
            if other != sender or resumed.startswith("--- "):
                continue
            # The next syscall row for this sender must complete this kill.
            # Never borrow a zero result across another same-PID syscall.
            assert re.fullmatch(r"<\.\.\. kill resumed>\s*\)\s*=\s*0", resumed)
            assert stamp < resumed_stamp < sender_exit
            return stamp
        raise AssertionError("no matching SIGTERM kill resume")
    raise AssertionError("no positively observed exact-target SIGTERM kill")


def lifecycle_ordering(trace, state):
    rows = trace_rows(trace)
    hooks = state["managed_hook_processes"]
    assert len(hooks) == 1
    hook = next(iter(hooks.values()))
    parent = state["original_owner"]["process"]["pid"]
    child = int(state["channel_endpoint"].split("/")[5])
    worker = state["timer"]["pid"]
    assert hook["ppid"] == parent
    hook_start = min(stamp for pid, stamp, call in rows if pid == hook["pid"] and "execve(" in call)
    wait_zero = wait_child_zero(rows, parent, hook["pid"])
    hook_end, _ = exit_zero(rows, hook["pid"], confirmed_status=0)
    parent_end, form = exit_zero(rows, parent, confirmed_status=state["native_exit"])
    child_end = min(
        stamp
        for pid, stamp, call in rows
        if pid == child and ("+++ killed by SIG" in call or "exit_group(0)" in call)
    )
    signal_worker = kill_term_zero(rows, hook["pid"], worker, sender_exit=hook_end)
    complete_worker = [
        stamp for pid, stamp, call in rows if pid == worker and "exit_group(0)" in call
    ]
    if complete_worker:
        worker_entry = worker_end = min(complete_worker)
    else:
        # A split zero argument is insufficient by itself. Bind actual zero
        # termination to this exact worker. A nonreturning exit need not have
        # a literal resumed row when its terminal status is positively known.
        worker_entry = min(
            stamp
            for pid, stamp, call in rows
            if pid == worker and re.search(r"exit_group\(0\s+<unfinished \.\.\.>", call)
        )
        worker_end = min(
            stamp for pid, stamp, call in rows if pid == worker and call == "+++ exited with 0 +++"
        )
        assert worker_entry < worker_end
    assert any(
        pid == worker and "--- SIGTERM" in call and f"si_pid={hook['pid']}" in call
        for pid, _, call in rows
    )
    assert (
        child_end
        < hook_start
        < signal_worker
        < worker_entry
        <= worker_end
        < hook_end
        < wait_zero
        < parent_end
    )
    assert hook_start * 10**9 > state["exit_submitted_ns"]
    assert hook_end - hook_start < 3
    return {
        "managed_hook": hook,
        "managed_hook_seconds": str(hook_end - hook_start),
        "parent_exit_syntax": form,
        "original_worker_signalled_by_hook": True,
        "child_death_before_hook": True,
        "hook_exit_zero_before_parent": True,
        "stdin_eof": "not inferred",
    }
