"""Known ordinary child only; exact existing Mac network confinement, no Native."""

import hashlib
import json
import platform
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "works"))

from tests.support.native_isolation import confinement_command
from tests.support.workspace import Workspace

CHILD = r"""
import ctypes, datetime, errno, json, os, shutil, subprocess, sys
import psutil
child = subprocess.Popen([sys.executable, '-I', '-c',
    "import sys;print('ready',flush=True);sys.stdin.readline()"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
results={}
try:
    assert child.stdout.readline()==b'ready\n'
    before=psutil.Process(child.pid).create_time()
    env={**os.environ, 'LC_ALL':'C', 'TZ':'UTC'}
    results['bare_ps_resolves_to_system']=shutil.which('ps')=='/bin/ps'
    for name, command in (
        ('native_async_argv', ['ps','-o','lstart=','-p',str(child.pid)]),
        ('private_unprivileged_copy', [sys.argv[1],'-o','lstart=','-p',str(child.pid)]),
        ('adapter_absolute_argv', ['/bin/ps','-o','lstart=','-p',str(child.pid)]),
        ('native_sync_shell', ['/bin/sh','-c',f'LC_ALL=C TZ=UTC ps -o lstart= -p {child.pid}']),
    ):
        try:
            value=subprocess.run(command,env=env,capture_output=True,timeout=1)
            results[name]={'returncode':value.returncode,'stdout_empty':not value.stdout,
                'stderr_empty':not value.stderr,
                'stderr_operation_not_permitted':b'Operation not permitted' in value.stderr}
            token=value.stdout.decode('ascii').strip()
            parsed=datetime.datetime.strptime(
                token,'%a %b %d %H:%M:%S %Y').replace(tzinfo=datetime.UTC)
            birth=datetime.datetime.fromtimestamp(int(before),datetime.UTC)
            derived=(('Mon','Tue','Wed','Thu','Fri','Sat','Sun')[birth.weekday()]+' '
                +('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec')[birth.month-1]
                +f' {birth.day:2d} {birth.hour:02d}:{birth.minute:02d}:{birth.second:02d}'
                +f' {birth.year:04d}')
            results[name]={'exit_zero':value.returncode==0,'stderr_empty':not value.stderr,
                'token_matches_child_birth_seconds':parsed.timestamp()==int(before),
                'token_equals_derived_birth_C_UTC':token==derived}
        except (OSError,ValueError,subprocess.SubprocessError) as error:
            results.setdefault(name,{}).update(error_type=type(error).__name__,
                errno=error.errno if isinstance(error,OSError) else None)
    process=psutil.Process(child.pid)
    results['known_child_process_info']={
        'birth_unchanged':process.create_time()==before,
        'exe_matches_python':Path(process.exe()).resolve()==Path(sys.executable).resolve(),
        'cwd_matches_fixture':process.cwd()==os.getcwd(),
        'parent_matches_controller':process.ppid()==os.getpid(),
        'uid_matches_controller':process.uids().real==os.getuid(),
    }
    libc=ctypes.CDLL('/usr/lib/libSystem.B.dylib',use_errno=True)
    libc.sysctl.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.c_uint,ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_size_t),ctypes.c_void_p,ctypes.c_size_t]
    libc.sysctl.restype=ctypes.c_int
    mib=(ctypes.c_int*4)(1,14,1,child.pid) # CTL_KERN/KERN_PROC/KERN_PROC_PID/known PID
    size=ctypes.c_size_t()
    ctypes.set_errno(0)
    status=libc.sysctl(mib,4,None,ctypes.byref(size),None,0)
    results['known_child_sysctl']={'query_succeeded':status==0,
        'errno':ctypes.get_errno() if status else 0,'size_positive':size.value>0}
    if status==0:
        buffer=ctypes.create_string_buffer(size.value)
        ctypes.set_errno(0)
        status=libc.sysctl(mib,4,buffer,ctypes.byref(size),None,0)
        results['known_child_sysctl'].update(read_succeeded=status==0,
            read_errno=ctypes.get_errno() if status else 0)
    child.communicate(b'done\n',timeout=2)
    results['normal_child_exit_zero']=child.returncode==0
finally:
    if child.poll() is None:
        child.kill();child.wait(timeout=2)
print(json.dumps(results,sort_keys=True))
""".replace("import psutil", "import psutil\nfrom pathlib import Path")


def main():
    assert sys.platform == "darwin"
    outputs = []
    for name, profile in ((n, p) for n in ("ordinary", "channels") for p in ("none", "current")):
        with tempfile.TemporaryDirectory(prefix="task028-procstart-") as directory:
            workspace = Workspace(Path(directory))
            environment = workspace.environment.copy()
            # The same capsule PATH suffixes; private bin is empty (no client symlink).
            environment.update(
                PATH=(str(workspace.bin) + ":" if name == "ordinary" else "")
                + str(Path(sys.executable).parent)
                + ":/usr/local/bin:/usr/bin:/bin",
                TERM="xterm-256color",
                ANTHROPIC_API_KEY="local-dummy",
                DISABLE_AUTOUPDATER="1",
                CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
            )
            if name == "channels":
                environment.update(
                    LANG="C.UTF-8",
                    LC_ALL="C.UTF-8",
                    GIT_HARNESS_DIR="selected",
                    GIT_HARNESS_FILE="channel.json",
                    GIT_HARNESS_CHANNEL_CASE_ROOT=directory,
                    NODE_EXTRA_CA_CERTS=str(Path(directory) / "unused-ca.pem"),
                )
                for key in (
                    "HTTP_PROXY",
                    "HTTPS_PROXY",
                    "ALL_PROXY",
                    "http_proxy",
                    "https_proxy",
                    "all_proxy",
                ):
                    environment[key] = "http://127.0.0.1:1"
                environment.update(
                    NO_PROXY="api.anthropic.com,platform.claude.com,127.0.0.1,localhost,::1",
                    no_proxy="api.anthropic.com,platform.claude.com,127.0.0.1,localhost,::1",
                )
            else:
                environment.update(
                    DISABLE_TELEMETRY="1",
                    DISABLE_ERROR_REPORTING="1",
                    CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
                )
            private_ps = workspace.bin / "private-ps"
            shutil.copyfile("/bin/ps", private_ps)
            private_ps.chmod(0o755)
            assert (
                hashlib.sha256(private_ps.read_bytes()).digest()
                == hashlib.sha256(Path("/bin/ps").read_bytes()).digest()
            )
            command = confinement_command(
                "darwin",
                [sys.executable, "-c", CHILD, str(private_ps)],
                {"sandbox-exec": "/usr/bin/sandbox-exec"},
            )
            if profile == "none":
                command = [sys.executable, "-c", CHILD, str(private_ps)]
            result = subprocess.run(
                command,
                env=environment,
                cwd=workspace.work,
                capture_output=True,
                timeout=15,
                check=True,
            )
            assert not result.stderr, "ordinary child unexpected stderr (not exported)"
            outputs.append(
                {"fixture": name, "confinement": profile, "observations": json.loads(result.stdout)}
            )
    print(
        json.dumps(
            {
                "platform": sys.platform,
                "architecture": platform.machine(),
                "profile": "exact confinement_command Darwin profile",
                "system_ps_setuid": bool(Path("/bin/ps").stat().st_mode & stat.S_ISUID),
                "private_copy_byte_identical_mode_0755": True,
                "native_client_invocations": 0,
                "environment_limits": (
                    "same capsule HOME/cwd/PATH system suffix and relevant locale/proxy/flags; "
                    "no Native, provisioned Node path, live TLS/provider or generated MCP config"
                ),
                "cases": outputs,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
