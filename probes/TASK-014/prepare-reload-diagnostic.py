"""Separate negative-expectation diagnostic; preserve original failed lifecycle probes."""
import ast,hashlib
from pathlib import Path
root=Path(__file__).parent;s=(root/'native-lifecycle-reload-counterexample-exact.py').read_text()
needle="old=[r for r in state['events'] if r['kind']=='old-probe-result'];assert len(old)==3 and all(r['nativeGuardThrew'] and r['nativeGuardStale'] and r['gateReleased'] for r in old)"
replacement="""old=[r for r in state['events'] if r['kind']=='old-probe-result'];assert len(old)==3 and all(r['gateReleased'] for r in old)
  by_epoch={r['epoch']:r for r in old}
  assert all(by_epoch[r['epoch']]['nativeGuardThrew'] and by_epoch[r['epoch']]['nativeGuardStale'] for r in starts[:2])
  assert not by_epoch[starts[2]['epoch']]['nativeGuardThrew'] and not by_epoch[starts[2]['epoch']]['nativeGuardStale']
  report['reload_old_readonly_getter_not_revoked_confirmed']=True"""
assert needle in s;s=s.replace(needle,replacement,1)
s=s.replace("report['native_stale_api_guard_observed']=True", "report['replacement_stale_guard_and_reload_counterexample_observed']=True",1)
s=s.replace("'native lifecycle/stale-instance recorder only; no authority/admission support'", "'negative reload diagnostic only; no lifecycle acceptance/authority/admission support'",1)
s=s.replace(" with offline_provider(steps=(Step(text='TASK014_FIXED_REPLY'),)*8) as provider:"," with offline_provider(steps=(Step(text='TASK014_FIXED_REPLY'),)*8) as provider:\n  report['provider_port']=provider.server_port",1)
s=s.replace("assert provider.requests and all(path.endswith('/chat/completions') for path,_ in provider.requests)","assert len(provider.requests)==2 and all(path.endswith('/chat/completions') for path,_ in provider.requests)",1)
ast.parse(s);(root/'native-reload-diagnostic.py').write_text(s);print('Diagnostic exact SHA256',hashlib.sha256(s.encode()).hexdigest())
