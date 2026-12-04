"""Observed assistant marker with exact content through ordinary View, no Native."""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
from tests.native.claude.channel_controller import View
from tests.native.claude.controller import resumed_content_visible
from tests.native.claude.failure_projection import resume_history_facts, _RESUME_HISTORY_TOKENS

rows=[]
for name,user,reply,expected in [('ASCII','❯ ','● ',True),('observed-Mac-marker','❯ ','⏺ ',True),('NBSP','❯\u00a0','● ',False),('missing-reply','❯ ',None,False)]:
 with tempfile.TemporaryDirectory(prefix='gh-resume-diagnostic-',dir='/tmp') as directory:
  root=Path(directory);first,second,fixed=_RESUME_HISTORY_TOKENS
  lines=['PRIVATE config/title',user+first,'  '+second]
  if reply is not None:lines.append(reply+fixed)
  lines.append('PRIVATE_END')
  actor="import os,sys,time;from pathlib import Path;os.write(1,('\\x1b[2J\\x1b[H'+sys.argv[1]).encode());root=Path(sys.argv[2]);end=time.monotonic()+5\nwhile not (root/'release').exists() and time.monotonic()<end:time.sleep(.01)\nassert (root/'release').exists()"
  view=View([sys.executable,'-I','-B','-c',actor,'\r\n'.join(lines),str(root)],{**os.environ,'TERM':'xterm-256color'},root)
  try:
   end=time.monotonic()+3
   while True:
    view.pump();text=view.renderer.capture()
    if 'PRIVATE_END' in text:break
    assert time.monotonic()<end
   facts=resume_history_facts(text)
   assert facts['exact_match']==resumed_content_visible(text)==expected
   assert 'PRIVATE' not in json.dumps(facts)
   assert facts['first_user_token_visible'] and facts['second_user_token_visible']
   assert facts['reply_token_visible']==(reply is not None)
   (root/'release').touch();end=time.monotonic()+3
   while view.status is None:assert time.monotonic()<end;view.pump()
   assert view.status==0
   rows.append(dict(case=name,facts=facts,unchanged_original_matcher_result=expected,normal_actor_exit=0))
  finally:assert not view.close()
print(json.dumps(dict(observations=rows,native_invocations=0,input_calls=0,qualification='Ordinary View verifies observed/legacy markers and original content gates only; current actual remains failed, no Native or wait change'),indent=2))
