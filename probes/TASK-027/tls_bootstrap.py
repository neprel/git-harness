"""Ephemeral Python-only TLS fixture using existing OfflineProvider support. No Claude."""

import hashlib
import http.client
import json
import re
import shutil
import ssl
import subprocess
import threading
from contextlib import contextmanager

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


@contextmanager
def fixture(folder):
    from tests.support.offline_provider import Handler, OfflineProvider

    ca, cert, key = certificates(folder)

    class Bootstrap(Handler):
        def permitted(self):
            if self.headers.get("Host") != HOST or self.headers.get("x-api-key") != "local-dummy":
                self.reject(401, "synthetic_auth_or_host_differs")
                return False
            if len(self.server.bootstrap) >= 4:
                self.reject(429, "bootstrap_limit")
                return False
            return True

        def do_POST(self):
            if not self.permitted():
                return
            if self.path != EVAL or self.headers.get_content_type() != "application/json":
                self.reject(400, "unexpected_bootstrap_route")
                return
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                self.reject(400, "invalid_probe_body_length")
                return
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict) or not isinstance(body.get("attributes"), dict):
                self.reject(400, "invalid_probe_eval_shape")
                return
            self.server.bootstrap.append(
                ("POST", self.path, hashlib.sha256(json.dumps(body).encode()).hexdigest())
            )
            self.json(FEATURES)

        def do_GET(self):
            if not self.permitted():
                return
            if self.path != POLICY:
                self.reject(404, "unexpected_bootstrap_route")
                return
            self.server.bootstrap.append(("GET", self.path, None))
            self.json(ALLOW)

    server = OfflineProvider((), 65536, 0)
    server.RequestHandlerClass = Bootstrap
    server.bootstrap = []
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(cert, key)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    server.socket.settimeout(2)
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
    thread.start()
    try:
        yield server, ca
    finally:
        server.release.set()
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
        assert not thread.is_alive(), "portable TLS fixture thread remains"


def request(
    server,
    ca,
    method,
    path,
    body=None,
    *,
    hostname=HOST,
    auth="local-dummy",
    trust=True,
    request_host=HOST,
):
    """Connect only to loopback while retaining normal hostname and chain verification."""
    context = ssl.create_default_context(cafile=str(ca) if trust else None)
    client = http.client.HTTPSConnection(hostname, server.server_port, context=context, timeout=3)
    import socket

    client._create_connection = lambda address, timeout, source_address=None: (
        socket.create_connection(("127.0.0.1", server.server_port), timeout, source_address)
    )
    try:
        encoded = json.dumps(body) if body is not None else None
        client.request(
            method,
            path,
            encoded,
            headers={"Host": request_host, "x-api-key": auth, "Content-Type": "application/json"},
        )
        response = client.getresponse()
        return response.status, json.loads(response.read())
    finally:
        client.close()
