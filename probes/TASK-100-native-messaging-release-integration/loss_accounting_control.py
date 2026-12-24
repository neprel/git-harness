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
print("Confirmed synthetic accounting limit; this control alone does not attribute a Native run.")


# PROPOSAL MODEL ONLY: not implemented storage behavior or product verification.
def proposed_delta(previous, current):
    if any(current.get(reason, 0) < count for reason, count in previous.items()):
        raise ValueError("cumulative omission count decreased or disappeared")
    return {reason: count - previous.get(reason, 0) for reason, count in current.items()
            if count > previous.get(reason, 0)}

previous = {reason: 4, "other": 3}
current = {reason: 8, "other": 3}
assert proposed_delta(previous, current) == {reason: 4}
assert proposed_delta(current, current) == {}
assert proposed_delta({}, current) == current
for invalid in ({reason: 3, "other": 3}, {reason: 8}):
    try:
        proposed_delta(previous, invalid)
    except ValueError:
        pass
    else:
        raise AssertionError("proposal must refuse a decreased/missing prior category")
aggregate = {reason: 20, "other": 9}
for key, count in proposed_delta(previous, current).items():
    aggregate[key] += count
assert aggregate == {reason: 24, "other": 9}
print("Reference proposal arithmetic passed; product mode/atomicity remain unimplemented.")
