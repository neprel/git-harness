"""Real Linux-owned bind-directory controls; no Darwin shared filesystem data.

Only ordinary Python/Bash runs in the existing image. The Linux Docker daemon's
owned-volume path supplies the bind source. Historical CI IDs/modes are unknown.
"""

import argparse
import hashlib
import json
import shlex
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "git-harness-task030-native:local"
PYTHON = "/workspace/works/.venv/bin/python"
WRITER = """import json,os,stat,sys
from pathlib import Path
p=Path('/reports/native-acceptance-ordinary.json')
s=p.parent.stat()
rows=Path('/proc/self/status').read_text().splitlines()
cap=next(row.split()[1] for row in rows if row.startswith('CapEff:'))
fact={'writer_uid':os.getuid(),'writer_gid':os.getgid(),'directory_uid':s.st_uid,
      'directory_gid':s.st_gid,'directory_mode':oct(stat.S_IMODE(s.st_mode)),
      'effective_capabilities':cap,'write_error_errno':None,'requested_exit':int(sys.argv[1])}
try:
    p.write_text(json.dumps({'tests':1,'failures':int(sys.argv[1]!='0'),
                            'errors':0,'skipped':0,'exit':int(sys.argv[1])}))
except OSError as error:
    fact['write_error_errno']=error.errno
print(json.dumps(fact),flush=True)
sys.exit(4 if fact['write_error_errno'] is not None else int(sys.argv[1]))
"""


def docker(*args, check=True):
    return subprocess.run(["docker", *args], capture_output=True, text=True, check=check)


def step_source(ref):
    source = (
        subprocess.check_output(
            ["git", "show", ref + ":.github/workflows/ci.yml"], cwd=ROOT, text=True
        )
        if ref
        else (ROOT / ".github/workflows/ci.yml").read_text()
    )
    workflow = json.loads(source)
    step = next(
        s["run"]
        for s in workflow["jobs"]["native-linux"]["steps"]
        if "NATIVE_CASE" in s.get("run", "")
    )
    return step


def flags(step, bind_source):
    line = next(line for line in step.splitlines() if line.startswith("harness_container="))
    arguments = shlex.split(line[len("harness_container=$(") : -1])
    selected = arguments[2 : arguments.index("--entrypoint")]
    index = selected.index("--mount")
    selected[index + 1] = "type=bind,source=" + bind_source + ",target=/reports"
    assert "--user" not in selected
    return selected


def run(owner, ref, expect_denied):
    name = "task037-ordinary-" + uuid.uuid4().hex
    volume = docker("volume", "create", name).stdout.strip()
    containers = [
        name + suffix for suffix in ("-prepare", "-before", "-fix", "-after", "-nonzero", "-reader")
    ]
    try:
        info = json.loads(docker("volume", "inspect", volume).stdout)[0]
        assert info["Driver"] == "local"
        mount = "type=volume,source=" + volume + ",target=/fixture"
        prepare = (
            "import os;from pathlib import Path;p=Path('/fixture/reports');p.mkdir();"
            f"os.chown(p,{owner},{owner});os.chmod(p,0o755)"
        )
        docker(
            "run",
            "--rm",
            "--name",
            containers[0],
            "--network",
            "none",
            "--mount",
            mount,
            "--entrypoint",
            PYTHON,
            IMAGE,
            "-I",
            "-B",
            "-c",
            prepare,
        )
        bind_source = info["Mountpoint"] + "/reports"
        step = step_source(ref)
        prep = step.split("if bash -e <<'NATIVE_CASE'\n", 1)[1].split("harness_container=", 1)[0]
        assert all(
            line in {"mkdir -p reports", "chmod 0777 reports"} or line.startswith("#") or not line
            for line in prep.splitlines()
        )
        writer_flags = flags(step, bind_source)

        def write(label, code):
            result = docker(
                "run",
                "--rm",
                "--name",
                label,
                *writer_flags,
                "--entrypoint",
                PYTHON,
                IMAGE,
                "-I",
                "-B",
                "-c",
                WRITER,
                str(code),
                check=False,
            )
            fact = json.loads(result.stdout)
            assert fact["writer_uid"] == 0 and fact["writer_gid"] == 0
            assert fact["directory_uid"] == owner and fact["directory_gid"] == owner
            assert not int(fact["effective_capabilities"], 16) & (1 << 1)  # no DAC_OVERRIDE
            return {"docker_exit": result.returncode, **fact}

        before = write(containers[1], 0)
        assert before["directory_mode"] == "0o755"
        assert before["write_error_errno"] == (None if owner == 0 else 13)
        assert before["docker_exit"] == (0 if owner == 0 else 4)
        # This is the controlled directory-owner role, not a change to the writer UID.
        docker(
            "run",
            "--rm",
            "--name",
            containers[2],
            "--network",
            "none",
            "--cap-drop",
            "ALL",
            "--user",
            f"{owner}:{owner}",
            "--mount",
            mount,
            "--workdir",
            "/fixture",
            "--entrypoint",
            "/bin/bash",
            IMAGE,
            "-e",
            "-c",
            prep,
        )
        after = write(containers[3], 0)
        nonzero = write(containers[4], 7)
        expected_mode = "0o755" if expect_denied else "0o777"
        assert (
            after["directory_mode"] == expected_mode and nonzero["directory_mode"] == expected_mode
        )
        assert after["write_error_errno"] == (13 if expect_denied else None)
        assert after["docker_exit"] == (4 if expect_denied else 0)
        assert nonzero["write_error_errno"] == (13 if expect_denied else None)
        assert nonzero["docker_exit"] == (4 if expect_denied else 7)
        read = (
            "import json,os,stat;from pathlib import Path;"
            "p=Path('/fixture/reports/native-acceptance-ordinary.json');"
            "s=p.stat() if p.exists() else None;"
            "print(json.dumps({'reader_uid':os.getuid(),'file_uid':s.st_uid if s else None,"
            "'file_mode':oct(stat.S_IMODE(s.st_mode)) if s else None,"
            "'report':json.loads(p.read_text()) if s else None}))"
        )
        reader = json.loads(
            docker(
                "run",
                "--rm",
                "--name",
                containers[5],
                "--network",
                "none",
                "--cap-drop",
                "ALL",
                "--user",
                f"{owner}:{owner}",
                "--mount",
                mount,
                "--entrypoint",
                PYTHON,
                IMAGE,
                "-I",
                "-B",
                "-c",
                read,
            ).stdout
        )
        assert reader["reader_uid"] == owner
        if expect_denied:
            assert reader["report"] is None
        else:
            assert reader["report"]["exit"] == 7
        for container in containers:
            assert docker("inspect", container, check=False).returncode != 0
        return {
            "controlled_owner": owner,
            "filesystem": "Linux local volume path bound at /reports",
            "historical_ci_ids_measured": False,
            "writer_flags": writer_flags,
            "workflow_preparation_as_directory_owner": prep,
            "workflow_ref": ref or "working-tree",
            "workflow_step_sha256": hashlib.sha256(step.encode()).hexdigest(),
            "before": before,
            "after": after,
            "nonzero": nonzero,
            "directory_owner_reads_final_report": reader,
            "owned_containers_removed_before_finally": True,
        }
    finally:
        for container in containers:
            docker("rm", "--force", container, check=False)
        docker("volume", "rm", volume)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workflow-ref")
    parser.add_argument("--expect-denied", action="store_true")
    args = parser.parse_args()
    result = run(args.owner, args.workflow_ref, args.expect_denied)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
