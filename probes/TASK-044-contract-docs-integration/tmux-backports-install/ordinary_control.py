"""Private ordinary Python/tmux control using the existing syscall audit only."""

import json
import os
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def controller(root):
    root.mkdir()
    sock, cfg, go = root / "socket", root / "tmux.conf", root / "go"
    cfg.write_text("set -g remain-on-exit on\n")
    child = root / "child.py"
    child.write_text(
        "import sys,time\nfrom pathlib import Path\n"
        "while not Path(sys.argv[1]).exists():time.sleep(.01)\n"
        "raise SystemExit(0)\n"
    )

    def tmux(*argv):
        return subprocess.check_output(
            ["/usr/bin/tmux", "-S", str(sock), *argv], text=True
        )

    observations = []
    try:
        pane = tmux("-f", str(cfg), "new-session", "-d", "-P", "-F", "#{pane_id}",
                    "-s", "ordinary", "exec " + shlex.join(
                        [sys.executable, "-I", "-B", str(child), str(go)]
                    )).strip()
        go.touch()
        end = time.monotonic() + 2
        while time.monotonic() < end:
            raw = tmux("display-message", "-p", "-t", pane,
                       "#{pane_pid}|#{pane_dead}|#{pane_dead_status}|#{pane_dead_signal}|END")
            values = raw.rstrip("\n").split("|")
            assert len(values) == 5 and values[-1] == "END", repr(raw)
            value = {"pid": values[0], "dead": values[1],
                     "status": values[2], "signal": values[3]}
            if not observations or value != observations[-1]:
                observations.append(value)
            if values[1] == "1" and (values[2] or values[3]):
                break
            tmux("capture-pane", "-p", "-t", pane)
            time.sleep(.01)
        result = {"observations": observations,
                  "final_zero": bool(observations and observations[-1]["dead"] == "1" and observations[-1]["status"] == "0" and observations[-1]["signal"] == ""),
                  "scope": "ordinary diagnostic, not a product timeout or native gate"}
        (root / "result.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result), flush=True)
    finally:
        subprocess.run(["/usr/bin/tmux", "-S", str(sock), "kill-server"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    import hashlib
    import git_harness
    source = json.loads(Path("/tmp/task044-source.json").read_text())
    for name, digest in source["product_files"].items():
        assert hashlib.sha256((Path("/workspace") / name).read_bytes()).hexdigest() == digest, name
    for name, digest in source["installed_files"].items():
        assert hashlib.sha256((Path(git_harness.__file__).parent.parent / name).read_bytes()).hexdigest() == digest, name
    assert hashlib.sha256(Path("/usr/bin/tmux").read_bytes()).hexdigest() == source["tmux_elf_sha256"]
    sys.path.insert(0, "/workspace/works")
    from tests.support.native_isolation import run_audited_client, enable_loopback, verify_isolation

    output = Path("/tmp/task044-ordinary-files")
    output.mkdir()
    home = output / "home"
    home.mkdir()
    environment = {"HOME": str(home), "PATH": "/usr/bin:/bin", "TERM": "xterm-256color"}
    enable_loopback()
    isolation = verify_isolation()
    results = {}
    for mode in ["existing_audit"]:
        root = output / mode
        argv = [sys.executable, "-I", "-B", __file__, "--controller", str(root)]
        result = run_audited_client(argv, environment=environment, cwd=output,
                                    trace=output / "network.trace", strace="/usr/bin/strace",
                                    timeout=8)
        assert result.returncode == 0, "ordinary audited controller failed"
        captured = json.loads((root / "result.json").read_text())
        assert captured["final_zero"], "ordinary child final tmux status unavailable/nonzero"
        results[mode] = {"returncode": result.returncode,
                         "stdout": result.stdout.decode(), "stderr": result.stderr.decode()}
    report = {"native_harness_calls": 0, "ordinary_program_only": True,
              "isolation": isolation, "results": results,
              "source_matches": len(source["product_files"]), "installed_matches": len(source["installed_files"]),
              "same_existing_audit": True, "historical_cause_proof": False,
              "tmux": subprocess.check_output(["/usr/bin/tmux", "-V"], text=True).strip(),
              "strace": subprocess.check_output(["/usr/bin/strace", "-V"], text=True).splitlines()[0]}
    (output / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--controller":
        controller(Path(sys.argv[2]))
    else:
        main()
