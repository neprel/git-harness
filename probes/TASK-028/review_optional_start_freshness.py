"""Pure-data proposed freshness counter; not production code or Native evidence."""
import json


def candidate(started_at_ms, kernel_birth_ns, stable_mtime_ns, stable_ctime_ns):
    # The known PID/UID/SID/cwd/version/pin and stable snapshot checks remain external.
    if type(started_at_ms) is not int or started_at_ms<=0:
        return False
    generated_ns=started_at_ms*1_000_000
    return kernel_birth_ns<generated_ns<=min(stable_mtime_ns,stable_ctime_ns)

cases=[
    ("fresh-current",100001,100000123456,100002000000,100002000000,True),
    ("same-PID-stale-record",150000,200000654321,150001000000,150001000000,False),
    ("touch-stale-file-only",150000,200000654321,202000000000,202000000000,False),
    ("coarse-boundary-unknown",100000,100000123456,100002000000,100002000000,False),
    ("claims-after-protected-write",100003,100000123456,100002000000,100002000000,False),
    ("missing-generation",None,100000123456,100002000000,100002000000,False),
    ("wrong-type-generation",True,100000123456,100002000000,100002000000,False),
]
result=[]
for name,generation,birth,modified,changed,expected in cases:
    actual=candidate(generation,birth,modified,changed)
    assert actual is expected
    result.append({"case":name,"candidate_current":actual})
# Two histories have identical currently observable timestamp/process facts.
# Fresh: current birth=200.2s, publication=210s, write=212s.
# Stale: old birth=100.1s, publication=210s, write=212s, crash=213s;
# clock moves back, PID is reused at 200.2s, observation is at 215s.
shared = dict(started_at_ms=210000, kernel_birth_ns=200200000000,
              stable_mtime_ns=212000000000, stable_ctime_ns=212000000000)
fresh = candidate(**shared)
stale = candidate(**shared)
assert fresh is True and stale is True
ambiguity = {"identical_observations":shared, "fresh_accepted":fresh,
             "stale_after_rollback_and_PID_reuse_accepted":stale,
             "equivalent_stale_refusal_proved":False,
             "present_old_birth_token_would_differ":True}
print(json.dumps({"pure_data_counter":result,"indistinguishable_histories":ambiguity,"scope":"proposed Darwin absent-token proof only; no product acceptance, no actual record timestamps reconstructed","PID_or_Native_queries":0,"clock_calls":0,"Native_invocations":0},indent=2))
