"""Synthetic-only source accounting control. Run from works/ with PYTHONPATH=."""
from tests.unit.test_antigravity_history import SID, candidate, edited
from git_harness.harnesses.antigravity import history

raw = candidate()
before = history.decode(raw, SID)
changed = edited(raw, "INSERT INTO gen_metadata(idx,data,size) VALUES(?,?,?)", (37, b"synthetic", 9))
full = history.decode(changed, SID)
incremental = history.decode(changed, SID, before.cursor)
counts = lambda value: {item.reason: item.count for item in value.losses}
reason = "antigravity.omitted_auxiliary_records"
assert before.events == full.events
assert before.cursor == full.cursor
assert counts(full)[reason] == counts(before)[reason] + 1
assert incremental.events == incremental.losses == ()
print("Confirmed synthetic accounting limit; actual Native mismatch vectors remain unknown.")
