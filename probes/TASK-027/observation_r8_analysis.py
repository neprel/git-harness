"""Offline analysis of retained r8 evidence; never starts Docker or Native."""

import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path


def trace_rows(raw):
    rows = []
    for line in raw.splitlines():
        match = re.match(r"\s*(\d+)\s+(\d+\.\d+)\s+(.+)", line)
        if match:
            rows.append((int(match[1]), Decimal(match[2]), match[3]))
    return rows


def exit_zero(rows, pid, *, confirmed_status):
    """Accept split exit arguments only with a matching resume and independent status."""
    assert confirmed_status == 0
    for who, stamp, call in rows:
        if who != pid:
            continue
        if "exit_group(0)" in call:
            return stamp, "complete zero argument plus independent exit status"
        if re.search(r"exit_group\(0\s+<unfinished \.\.\.>", call):
            assert any(
                who2 == pid and stamp2 > stamp and "<... exit_group resumed>" in call2
                for who2, stamp2, call2 in rows
            )
            return stamp, "split zero argument/resumed plus independent exit status"
    raise AssertionError("no positively observed zero exit argument")


def analyze(folder):
    state = json.loads((folder / "controller.json").read_text())
    capsule = json.loads((folder / "capsule.json").read_text())
    driver = json.loads((folder / "driver.json").read_text())
    raw = (folder / "observation.trace").read_text()
    rows = trace_rows(raw)
    assert state["result"] == "observation-complete" and state["native_exit"] == 0
    assert capsule["controller_exit"] == 0 and state["forced_fixture_cleanup"] is False
    assert driver["exit"] == 1 and capsule["result"] == "failed"
    assert capsule["error"] == "ValueError('min() iterable argument is empty')"
    assert driver["container_removed"] is True and driver["export_exit"] == 0
    assert len(state["managed_hook_processes"]) == 1
    hook = next(iter(state["managed_hook_processes"].values()))
    parent = state["original_owner"]["process"]["pid"]
    child = int(state["channel_endpoint"].split("/")[5])
    worker = state["timer"]["pid"]
    assert hook["ppid"] == parent
    hook_start = min(stamp for pid, stamp, call in rows if pid == hook["pid"] and "execve(" in call)
    wait_zero = next(
        stamp
        for pid, stamp, call in rows
        if pid == parent and f"wait4({hook['pid']}," in call and "WEXITSTATUS(s) == 0" in call
    )
    hook_end, _ = exit_zero(rows, hook["pid"], confirmed_status=0)
    parent_end, parent_form = exit_zero(rows, parent, confirmed_status=state["native_exit"])
    child_end = min(
        stamp for pid, stamp, call in rows if pid == child and "+++ killed by SIGTERM +++" in call
    )
    signal_worker = next(
        stamp
        for pid, stamp, call in rows
        if pid == hook["pid"] and f"kill({worker}, SIGTERM) = 0" in call
    )
    worker_end = min(
        stamp for pid, stamp, call in rows if pid == worker and "exit_group(0)" in call
    )
    assert any(
        pid == worker and "--- SIGTERM" in call and f"si_pid={hook['pid']}" in call
        for pid, _, call in rows
    )
    assert child_end < hook_start < signal_worker < worker_end < hook_end < wait_zero < parent_end
    assert hook_start * 10**9 > state["exit_submitted_ns"]
    assert hook_end - hook_start < 3
    graph = json.loads((folder / "after-exit-native-graph.json").read_text())
    by_uuid = {row["uuid"]: row for row in graph if "uuid" in row}
    automatic = state["history"]["after_automatic_end"]
    baseline = state["history"]["before_reply"]
    assert [event["role"] for event in baseline["events"]] == ["user"]
    assert state["history"]["before_exit_unsynced"] == baseline
    assert [event["role"] for event in automatic["events"]] == ["user", "assistant"]
    assert automatic["events"][:1] == baseline["events"]
    assert state["history"]["after_manual_noop"] == automatic
    user, assistant = automatic["events"]
    for event in (user, assistant):
        row = by_uuid[event["provenance"]["source_id"]]
        assert row["index"] == event["provenance"]["record_index"]
        text = row["synthetic_content"]
        if isinstance(text, list):
            text = text[0]["text"]
        assert event["content"]["text"] == text
    chain, key = [], assistant["provenance"]["source_id"]
    while key:
        assert key not in chain
        chain.append(key)
        key = by_uuid[key].get("parentUuid")
    assert chain[-1] == user["provenance"]["source_id"]
    assert state["timer_alive_before_exit"] is True
    assert state["timer_after_end"] == {"same_process_alive": False, "records": []}
    assert state["descriptor_after_end"] == state["original_descriptor"]
    assert state["history"]["automatic_cursors_match_native_prefix"]
    assert state["history"]["native_original_prefix_preserved"]
    assert state["history"]["native_unchanged_by_manual_sync"]
    assert capsule["http_counts"]["main"] == 1 and capsule["http_counts"]["title"] == 0
    assert not capsule["rejections"]
    return {
        "kind": "separate offline qualification; original capsule remains failed",
        "source_trace_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "native_invocations_by_analysis": 0,
        "actual_native_exit": state["native_exit"],
        "native_parent_pid": parent,
        "mcp_child_pid": child,
        "managed_hook_pid": hook["pid"],
        "timer_pid": worker,
        "timeline": {
            "mcp_SIGTERM_death": str(child_end),
            "hook_first_exec": str(hook_start),
            "hook_SIGTERM_to_original_timer": str(signal_worker),
            "timer_zero_exit_request": str(worker_end),
            "hook_exit_zero": str(hook_end),
            "native_wait_hook_zero": str(wait_zero),
            "native_exit_request": str(parent_end),
        },
        "managed_hook_seconds": str(hook_end - hook_start),
        "parent_exit_syntax": parent_form,
        "full_graph_rows": len(graph),
        "actual_assistant_to_user_chain": chain,
        "canonical_roles_before_reply": ["user"],
        "canonical_roles_after_automatic_end": ["user", "assistant"],
        "before_manual_sync": True,
        "original_timer_signalled_by_managed_hook": True,
        "manual_events_and_checkpoint_noop": True,
        "stdin_eof": "not established or inferred",
        "driver_exit": driver["exit"],
        "capsule_result": capsule["result"],
        "scope_consumed": True,
        "native_rerun": False,
    }


if __name__ == "__main__":
    folder = Path(__file__).parent / "observation-native-result-r8"
    output = Path(__file__).with_name("observation-r8-analysis.json")
    output.write_text(json.dumps(analyze(folder), indent=2) + "\n")
