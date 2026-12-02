"""Literal fake TUI; infrastructure smoke only, no native harness."""
import os,select,sys,termios,time,tty
from pathlib import Path
old=termios.tcgetattr(0);tty.setraw(0)
try:
 print('TASK011_TMUX_SMOKE_READY',flush=True)
 data=b'';deadline=time.monotonic()+10
 while time.monotonic()<deadline and not Path('/tmp/task011-smoke-exit').exists():
  if select.select([0],[],[],.05)[0]:
   data+=os.read(0,4096)
   if data.decode('utf-8',errors='ignore')=='smoke Ω':print('SMOKE_INPUT:smoke Ω',flush=True)
 print('TASK011_TMUX_SMOKE_EXIT',flush=True)
finally:termios.tcsetattr(0,termios.TCSANOW,old)
