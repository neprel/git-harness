"""Disposable verified canonical-host TLS fixture; existing OS OpenSSL only."""

import re
import shutil
import subprocess
import sys

HOST = "api.anthropic.com"
EVAL = "/api/eval/sdk-zAZezfDKGoZuXXKe"
POLICY = "/api/claude_code/policy_limits"
FEATURES = {"features": {"tengu_harbor": {"defaultValue": True}}}
ALLOW = {
    "restrictions": {"allow_channels": {"allowed": True}},
    "compliance_taints": [],
    "monitoring_notice": None,
    "defaults": {},
}


def verify_mock(ca, environment, cwd, *, hostnames, port=443):
    """Actual isolated child TLS handshake; no HTTP request or provider quota used."""
    script = """
import socket,ssl,sys
context=ssl.create_default_context(cafile=sys.argv[1])
for hostname in sys.argv[3:]:
 with socket.create_connection(('127.0.0.1',int(sys.argv[2])),1) as connection:
  with context.wrap_socket(connection,server_hostname=hostname):pass
"""
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-c", script, str(ca), str(port), *hostnames],
        env=environment,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=5,
    )
    assert result.returncode == 0, "child canonical-name verified TLS mock is unavailable"
    return {"child_tls": "verified", "hostnames": list(hostnames), "http_requests": 0}


def certificates(folder, *, hostnames=(HOST,)):
    """Existing OS OpenSSL generates disposable fixtures; no new installed dependency."""
    openssl = shutil.which("openssl")
    if openssl is None:
        raise RuntimeError(
            "existing OpenSSL test tool is unavailable; do not install automatically"
        )
    ca_config = folder / "ca.cnf"
    ca_config.write_text(
        "[req]\ndistinguished_name=dn\nx509_extensions=ext\nprompt=no\n"
        "[dn]\nCN=Git Harness portable probe CA\n[ext]\n"
        "basicConstraints=critical,CA:TRUE\nkeyUsage=critical,keyCertSign,cRLSign\n"
        "subjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid:always\n"
    )
    server_config = folder / "server.cnf"
    assert hostnames and all(re.fullmatch(r"[a-z0-9.-]+", name) for name in hostnames)
    names = ",".join("DNS:" + name for name in hostnames)
    server_config.write_text(
        "[req]\ndistinguished_name=dn\nreq_extensions=req_ext\nprompt=no\n"
        f"[dn]\nCN={HOST}\n[req_ext]\nsubjectAltName={names}\n"
        f"[ext]\nsubjectAltName={names}\n"
        "basicConstraints=critical,CA:FALSE\n"
        "keyUsage=critical,digitalSignature,keyEncipherment\n"
        "extendedKeyUsage=serverAuth\n"
        "subjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid,issuer\n"
    )
    commands = [
        [
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "1",
            "-config",
            str(ca_config),
            "-keyout",
            str(folder / "ca.key"),
            "-out",
            str(folder / "ca.pem"),
        ],
        [
            "req",
            "-new",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-config",
            str(server_config),
            "-keyout",
            str(folder / "server.key"),
            "-out",
            str(folder / "server.csr"),
        ],
        [
            "x509",
            "-req",
            "-in",
            str(folder / "server.csr"),
            "-CA",
            str(folder / "ca.pem"),
            "-CAkey",
            str(folder / "ca.key"),
            "-CAcreateserial",
            "-days",
            "1",
            "-extfile",
            str(server_config),
            "-extensions",
            "ext",
            "-out",
            str(folder / "server.pem"),
        ],
    ]
    for command in commands:
        subprocess.run([openssl, *command], check=True, capture_output=True, timeout=15)
    for name in ("ca.key", "server.key"):
        (folder / name).chmod(0o600)
    return folder / "ca.pem", folder / "server.pem", folder / "server.key"
