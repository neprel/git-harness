"""Offline r8 verification; no process launch, original bundle writes or Native."""
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path


def calls(raw):
    pending = {}
    result = []
    for line in raw.splitlines():
        match = re.match(r"\s*(\d+)\s+(\d+\.\d+)\s+(.+)", line)
        if not match:
            continue
        pid, stamp, body = int(match[1]), match[2], match[3]
        resumed = re.match(r"<\.\.\. (\w+) resumed>(.*)", body)
        if resumed:
            previous = pending.pop(pid, None)
            if previous is None or previous[1] != resumed[1]:
                continue
            began, _, prefix = previous
            result.append({"pid": pid, "time": began, "resumed_at": stamp, "call": prefix + resumed[2]})
        elif "<unfinished ...>" in body:
            name = re.match(r"(\w+)\(", body)
            if name:
                pending[pid] = (stamp, name[1], body.split("<unfinished ...>")[0].rstrip())
        else:
            result.append({"pid": pid, "time": stamp, "call": body})
    return result


def main():
    root = Path(__file__).parent
    bundle = root.parent / "observation-native-result-r8"
    state = json.loads((bundle / "controller.json").read_text())
    capsule = json.loads((bundle / "capsule.json").read_text())
    driver = json.loads((bundle / "driver.json").read_text())
    command = json.loads((bundle / "commands.json").read_text())
    history = state["history"]
    before, automatic = history["before_reply"], history["after_automatic_end"]
    assert [e["role"] for e in before["events"]] == ["user"]
    assert history["before_exit_unsynced"] == before
    assert automatic["events"][:1] == before["events"]
    assert [e["role"] for e in automatic["events"]] == ["user", "assistant"]
    assert automatic["events"][1]["content"]["text"] == "TASK027_FIXED_CHANNEL_REPLY"
    assert history["after_manual_noop"] == automatic
    assert history["native_original_prefix_preserved"] and history["automatic_cursors_match_native_prefix"]
    assert history["native_unchanged_by_manual_sync"]
    cli = state["cli"]
    assert [e["exit"] for e in cli] == [0, 0, 5, 0, 0, 0]
    manual = json.loads(cli[-1]["stdout"])
    assert manual["added_count"] == 0 and manual["changed"] is False
    rows = json.loads((bundle / "after-exit-native-graph.json").read_text())
    reply = json.loads((bundle / "reply-unsynced-native-graph.json").read_text())
    held = json.loads((bundle / "held-user-native-graph.json").read_text())
    assert len(rows) == 22 and len(reply) == 17 and len(held) == 3
    assert [e["line_sha256"] for e in rows[:17]] == [e["line_sha256"] for e in reply]
    assert [e["line_sha256"] for e in rows[:3]] == [e["line_sha256"] for e in held]
    by_id = {e["uuid"]: e for e in rows if "uuid" in e}
    leaf = next(e["leafUuid"] for e in reversed(rows) if e["type"] == "last-prompt")
    path = []
    while leaf:
        row = by_id[leaf]
        assert row["index"] not in path
        path.append(row["index"])
        leaf = row.get("parentUuid")
    path.reverse()
    assert path == [5, 6, 7, 8, 9, 10, 11, 12]
    for event in automatic["events"]:
        provenance = event["provenance"]
        row = rows[provenance["record_index"]]
        assert row["uuid"] == provenance["source_id"]
        content = row["synthetic_content"]
        text = content if isinstance(content, str) else content[0]["text"]
        assert text == event["content"]["text"]
    assert rows[5]["isMeta"] is True and rows[5]["message_role"] == "user"
    before_cursor = next(iter(before["sessions"].values()))["cursor"]
    after_cursor = next(iter(automatic["sessions"].values()))["cursor"]
    assert before_cursor["record_count"] == 10 and after_cursor["record_count"] == 20
    assert after_cursor["byte_offset"] > before_cursor["byte_offset"]
    assert state["timer"]["pid"] == 188 and state["timer_alive_before_exit"]
    assert state["timer_after_end"] == {"same_process_alive": False, "records": []}
    assert state["original_descriptor"] == state["descriptor_after_end"]
    assert state["native_exit"] == 0 and not state["forced_fixture_cleanup"]
    assert capsule["result"] == "failed" and capsule["controller_exit"] == 0
    assert capsule["error"] == "ValueError('min() iterable argument is empty')"
    assert driver["exit"] == 1 and driver["export_exit"] == 0 and driver["container_removed"]
    assert command[-1]["argv"][:3] == ["docker", "rm", "--force"] and command[-1]["exit"] == 0
    trace = calls((bundle / "observation.trace").read_text())
    def first(pid, expression):
        return next(e for e in trace if e["pid"] == pid and re.search(expression, e["call"]))
    child = first(141, r"killed by SIGTERM")
    hook_begin = first(216, r"^execve\(")
    timer_signal = first(216, r"^kill\(188, SIGTERM\) = 0$")
    timer_end = first(188, r"^exit_group\(0\)")
    hook_end = first(216, r"^exit_group\(0\)")
    parent_end = first(61, r"^exit_group\(0\)")
    events = [child, hook_begin, timer_signal, timer_end, hook_end, parent_end]
    assert [Decimal(e["time"]) for e in events] == sorted(Decimal(e["time"]) for e in events)
    assert "resumed_at" in parent_end
    duration = Decimal(hook_end["time"]) - Decimal(hook_begin["time"])
    assert 0 < duration < 3
    assert state["managed_hook_processes"]["216"]["ppid"] == 61
    eof = [e for e in trace if e["pid"] == 141 and re.search(r"^read\((?:0|0x0),.*\) = (?:0|0x0)$", e["call"])]
    assert not eof
    result = {
        "original_driver_result": "failed; preserved", "original_controller_result": "observation-complete",
        "independent_offline_result": "qualified functional proof verified",
        "actual_graph_indices": path, "user_record_index": 5, "assistant_record_index": 10,
        "automatic_events_before_manual_sync": 2, "cursor_record_counts": [10, 20],
        "manual_sync_added": 0, "manual_sync_changed": False,
        "managed_hook_duration_seconds": str(duration), "ordering": events,
        "child_stdin_EOF_observed": False, "export_exit": 0, "removed": True,
        "reviewer_native_executions": 0,
        "bundle_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(bundle.iterdir()) if p.is_file()},
    }
    (root / "r8-verification.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print("Verified actual graph/history/worker stop/normal exit offline; original capsule failure preserved.")


if __name__ == "__main__":
    main()
