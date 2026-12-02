"""Python-only reproduction of TLS-copy permissions; never invokes Native."""

import json
import subprocess
import tempfile
from pathlib import Path

from run_observation import IMAGE, install_tls
from tls_bootstrap import certificates


def main():
    output = Path.cwd().parent / "probes/TASK-027/observation-tls-transfer-fixed"
    output.mkdir()
    commands = []
    container = None
    report = {"native_client_invocations": 0, "image": IMAGE}

    def run(argv):
        result = subprocess.run(argv, capture_output=True, text=True, timeout=30)
        commands.append({"argv": argv, "exit": result.returncode})
        if result.returncode:
            raise RuntimeError(result.stderr)
        return result.stdout

    try:
        with tempfile.TemporaryDirectory(prefix="task027-tls-copy-") as temporary:
            staging = Path(temporary)
            tls = staging / "tls"
            tls.mkdir(mode=0o700)
            certificates(tls)
            container = run(
                [
                    "docker",
                    "create",
                    "--platform",
                    "linux/arm64",
                    "--network",
                    "none",
                    "--cap-drop",
                    "ALL",
                    "--cap-add",
                    "SYS_PTRACE",
                    "--cap-add",
                    "NET_BIND_SERVICE",
                    "--security-opt",
                    "no-new-privileges",
                    "--entrypoint",
                    "/bin/sleep",
                    IMAGE,
                    "infinity",
                ]
            ).strip()
            run(["docker", "start", container])
            run(["docker", "cp", str(tls), container + ":/fixture-tls-copied"])
            code = """
import json,os,ssl,traceback
from pathlib import Path
root=Path('/fixture-tls-copied')
rows=[]
for path in [root,root/'server.pem',root/'server.key']:
 try:
  stat=path.stat()
  rows.append({'name':path.name,'uid':stat.st_uid,'gid':stat.st_gid,'mode':oct(stat.st_mode&0o777)})
 except OSError as error:
  rows.append({'name':path.name,'error':repr(error)})
report={'uid':os.getuid(),'files':rows}
try:
 ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(root/'server.pem',root/'server.key')
 report['result']='loaded'
except Exception as error:
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
print(json.dumps(report,indent=2))
"""
            argv = [
                "docker",
                "exec",
                container,
                "/workspace/works/.venv/bin/python",
                "-I",
                "-c",
                code,
            ]
            report["copied"] = json.loads(run(argv))
            # Recreate the same private files with caller-owned extraction. Do not
            # add DAC_OVERRIDE/CHOWN or weaken secret file/directory permissions.
            install_tls(run, tls, staging, container)
            argv[-1] = code.replace("/fixture-tls-copied", "/fixture-tls")
            report["extracted"] = json.loads(run(argv))
            assert report["copied"]["result"] == "failed", report
            assert report["extracted"]["result"] == "loaded", report
            directory, _, key = report["extracted"]["files"]
            assert directory["uid"] == key["uid"] == report["extracted"]["uid"]
            assert directory["mode"] == "0o700" and key["mode"] == "0o600"
            report["result"] = "reproduced-and-private-extraction-verified"
    except Exception as error:
        report["error"] = repr(error)
    finally:
        if container:
            try:
                run(["docker", "rm", "--force", container])
                report["container_removed"] = True
            except Exception as error:
                report["remove_error"] = repr(error)
        output.joinpath("report.json").write_text(json.dumps(report, indent=2) + "\n")
        output.joinpath("commands.json").write_text(json.dumps(commands, indent=2) + "\n")
    return 0 if report.get("result") == "reproduced-and-private-extraction-verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
