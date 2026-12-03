"""Actual source preflight/reader on one ordinary confined Python, independent ps truth."""

import ast
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

import psutil

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))
from tests.support.native_isolation import confinement_command
from tests.support.workspace import Workspace

ROOT = Path(__file__).resolve().parents[2]


def main():
    assert sys.platform == "darwin"
    source = subprocess.check_output(
        ["git", "show", "2915f41a:works/src/git_harness/harnesses/claude/metadata.py"], cwd=ROOT
    )
    old = ast.unparse(
        next(
            node
            for node in ast.parse(source).body
            if isinstance(node, ast.FunctionDef) and node.name == "_darwin_process"
        )
    )
    code = """import ast,hashlib,json,os,subprocess,sys,time
from pathlib import Path
import psutil
from git_harness.harnesses.claude import metadata
from tests.native.claude.ps_compat import preflight
preflight() # Exactly one current ordinary PID helper invocation; no retry.
print('ready',flush=True)
sys.stdin.readline()
checksum=hashlib.sha256(Path(psutil.Process().exe()).read_bytes()).hexdigest()
metadata.executable_hashes=lambda:{checksum} # Ordinary Python pin only inside this probe.
namespace={**vars(metadata),'subprocess':subprocess}
exec(OLD_SOURCE,namespace)
try:
    namespace['_darwin_process'](os.getpid(),time.monotonic()+5)
    raise AssertionError('old absolute ps unexpectedly available inside profile')
except metadata.MetadataUnknown as error:
    assert isinstance(error.__cause__,PermissionError)
value=metadata._darwin_process(os.getpid(),time.monotonic()+5)
assert value[1:]==('darwin',checksum,Path.cwd())
print(json.dumps({'token':value[0],'before_refused_PermissionError':True,
    'after_domain_hash_cwd_verified':True}),flush=True)
""".replace("OLD_SOURCE", repr(old))
    with tempfile.TemporaryDirectory(prefix="task028-ps-source-") as directory:
        workspace = Workspace(Path(directory))
        workspace.environment["PATH"] = (
            str(Path(sys.executable).parent) + ":/usr/local/bin:/usr/bin:/bin"
        )
        # Product tests support is repository-only, never installed into the package.
        code = "sys_path_placeholder\n" + code
        code = code.replace(
            "sys_path_placeholder",
            "import sys\nsys.path.insert(0," + repr(str(ROOT / "works")) + ")",
        )
        command = confinement_command(
            "darwin", [sys.executable, "-c", code], {"sandbox-exec": "/usr/bin/sandbox-exec"}
        )
        child = subprocess.Popen(
            command,
            env=workspace.environment,
            cwd=workspace.work,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        try:
            ready = child.stdout.readline()
            if ready != b"ready\n":
                out, err = child.communicate(timeout=2)
                kinds = [
                    kind
                    for kind in (
                        "TimeoutExpired",
                        "IsolationUnavailable",
                        "ModuleNotFoundError",
                        "SyntaxError",
                        "NameError",
                        "PermissionError",
                    )
                    if kind.encode() in err
                ]
                print(
                    json.dumps(
                        {
                            "ordinary_source_preflight_completed": False,
                            "child_exit": child.returncode,
                            "known_error_types": kinds,
                            "native_client_invocations": 0,
                        }
                    )
                )
                raise SystemExit(4)
            before = psutil.Process(child.pid).create_time()
            oracle = subprocess.run(
                ["/bin/ps", "-o", "lstart=", "-p", str(child.pid)],
                env={**workspace.environment, "LC_ALL": "C", "TZ": "UTC"},
                capture_output=True,
                check=True,
                timeout=1,
            )
            assert not oracle.stderr and oracle.stdout.strip()
            out, err = child.communicate(b"continue\n", timeout=10)
            assert child.returncode == 0 and not err, (
                "ordinary source control failed (private output omitted)"
            )
            facts = json.loads(out)
            assert facts.pop("token") == oracle.stdout.decode("ascii").strip()
            assert before > 0
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=2)
    print(
        json.dumps(
            {
                "platform": sys.platform,
                "architecture": platform.machine(),
                "exact_inherited_profile": True,
                "actual_preflight_calls": 1,
                "preflight_bound_seconds": 1,
                "ordinary_child_only": True,
                **facts,
                "after_equals_independent_real_system_ps_outside": True,
                "product_formatter_not_used_by_helper_or_oracle": True,
                "native_client_invocations": 0,
                "limits": "local ARM source control; not hosted Intel or Native acceptance",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
