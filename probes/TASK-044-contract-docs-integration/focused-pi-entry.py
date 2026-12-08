import os,json
from pathlib import Path

p = Path("tests/native/pi/controller.py")
s = p.read_text()
needle = '        if not self.trusted and self.trust_at is None'
assert s.count(needle) == 1
s = s.replace(needle, '        if self.trusted and not target.path.exists():\n            Path("/tmp/pi-startup-frame.json").write_text(json.dumps({"trusted": self.trusted, "target_present": False, "frame": plain[-6000:]}))\n' + needle)
p.write_text(s)

os.execv("/usr/local/bin/uv", ['uv', 'run', '--locked', '--offline', '--no-sync', 'python', 'scripts/run_native.py', '--inside', '--manifest', '/opt/native/manifest.json', '--client', 'pi', '--suite', 'acceptance', '--report', '/tmp/focused-report.json'])
