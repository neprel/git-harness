"""Readonly replay of frozen predicate against actually exported native frame."""
import ast,hashlib,json,re
from pathlib import Path
p=Path('../probes/TASK-011');raw=(p/'footer-native-controller-first-exact.py').read_bytes()
tree=ast.parse(raw);fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='footer')
context={'re':re};exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),'frozen-footer','exec'),context)
frame=(p/'native-footer-first/final.txt').read_text()
hooks=[json.loads(line) for line in (p/'native-footer-first/embedded-hooks.jsonl').read_text().splitlines()]
sid=hooks[0]['payload']['session_id']
original=context['footer'](frame,sid)
line=next(line for line in frame.splitlines() if sid in line and 'Ready' in line)
assert original is None and sid in line
candidate=ast.parse(ast.unparse(fn).replace('screen.splitlines()', 'screen.rstrip().splitlines()')).body[0]
context2={'re':re};exec(compile(ast.fix_missing_locations(ast.Module(body=[candidate],type_ignores=[])),'trimmed-footer-candidate','exec'),context2)
assert context2['footer'](frame,sid)==line
wrong=sid[:-1]+('0' if sid[-1]!='0' else '1');assert context2['footer'](frame,wrong) is None
lines=frame.splitlines();trailing=len(lines)-len(frame.rstrip().splitlines())
print(json.dumps({'result':'reproduced_fixture_predicate_failure','native_invocations':0,'controller_sha256':hashlib.sha256(raw).hexdigest(),'frame_sha256':hashlib.sha256(frame.encode()).hexdigest(),'exact_native_sid':sid,'frame_lines':len(lines),'trailing_blank_rows':trailing,'full_sid_ready_line_index':lines.index(line),'frozen_last8_predicate_match':original,'trim_trailing_blank_rows_candidate_match':line,'wrong_full_sid_refused':True,'scope':'saved native frame replay only; no draft/narrow/normalquit or ready-input proof'},indent=2))
