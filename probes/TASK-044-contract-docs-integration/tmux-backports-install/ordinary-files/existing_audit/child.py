import sys,time
from pathlib import Path
while not Path(sys.argv[1]).exists():time.sleep(.01)
raise SystemExit(0)
