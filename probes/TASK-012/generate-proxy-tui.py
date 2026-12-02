import ast
from pathlib import Path
root=Path(__file__).parent;c=(root/'pty-complete-controller.py').read_text()
c=c.replace('import errno,fcntl,json,os,pty,re,select,signal,struct,sys,termios,time','import errno,fcntl,json,os,pty,re,select,shutil,signal,struct,sys,termios,time')
c=c.replace("   if str(Path.cwd()) in compact and 'Yes,Itrustthisfolder' in compact:", "   if str(Path.cwd()) in compact and 'Yes,Itrustthisfolder' in compact:\n    compact=compact[compact.rfind('Accessingworkspace:'):]")
needle=" Path('/evidence/tui-output.bin').write_bytes(transcript)";assert needle in c
c=c.replace(needle,""" folder=Path('/evidence/native-transcripts');folder.mkdir()
 for path in Path(os.environ['CLAUDE_CONFIG_DIR']).glob('projects/**/*.jsonl'):
  if path.stem==native_id:shutil.copyfile(path,folder/path.name)
"""+needle,1)
ast.parse(c);(root/'pty-proxy-complete-controller.py').write_text(c)
s=(root/'native-tui-complete295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  s=s.replace(ast.get_source_segment(s,node.args[0]),repr(c),1);break
else:raise RuntimeError('controller absent')
s=s.replace("import hashlib,json,shutil,sys,uuid", "import hashlib,json,shutil,sys,uuid,threading\nfrom http.server import BaseHTTPRequestHandler,ThreadingHTTPServer",1)
s=s.replace("try:\n enable_loopback()", "proxy=None;proxy_thread=None;proxy_requests=[]\ntry:\n enable_loopback()",1)
needle=" with offline_provider(steps=(Step(text='TASK012_FIXED_REPLY'),)) as provider:";assert needle in s
s=s.replace(needle,""" class RejectProxy(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def reject_local(self):
   proxy_requests.append({'method':self.command,'destination':self.path,'status':503,'action':'no_resolution_forwarding_or_tunnel'})
   self.send_error(503,'private offline rejecting proxy')
  do_CONNECT=reject_local
  do_GET=reject_local
  do_POST=reject_local
  do_HEAD=reject_local
 proxy=ThreadingHTTPServer(('127.0.0.1',0),RejectProxy)
 proxy_thread=threading.Thread(target=proxy.serve_forever,daemon=True);proxy_thread.start()
 proxy_url=f'http://127.0.0.1:{proxy.server_port}'
 environment.update(HTTP_PROXY=proxy_url,HTTPS_PROXY=proxy_url,ALL_PROXY=proxy_url,http_proxy=proxy_url,https_proxy=proxy_url,all_proxy=proxy_url,NO_PROXY='127.0.0.1,localhost,::1',no_proxy='127.0.0.1,localhost,::1',CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL='1')
 with offline_provider(steps=(Step(text='TASK012_FIXED_REPLY'),)*8) as provider:""",1)
s=s.replace("'--no-chrome','TASK012_FIRST_SYNTHETIC_PROMPT'", "'--no-chrome','--permission-mode','manual','TASK012_FIRST_SYNTHETIC_PROMPT'",1)
needle="finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\\n')";assert needle in s
s=s.replace(needle,"""finally:
 report['proxy_requests']=proxy_requests
 if proxy is not None:
  proxy.shutdown();proxy.server_close();proxy_thread.join(3)
  report['proxy_thread_stopped']=not proxy_thread.is_alive()
 (output/'report.json').write_text(json.dumps(report,indent=2)+'\\n')""",1)
ast.parse(s);(root/'native-tui-proxy295.py').write_text(s)
