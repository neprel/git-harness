import hashlib
import json
import os
import uuid
from pathlib import Path

import psutil
from own_server_hook import CLIENT, PIN, ROOT


def verified_origin(payload):
    sid = payload.get("conversationId")
    if not isinstance(sid, str) or str(uuid.UUID(sid)) != sid:
        return False
    owner = json.loads((ROOT / "owner.json").read_text())
    work = Path(owner["launch_directory"])
    if not work.is_relative_to(ROOT / "work") or str(work) not in payload.get("workspacePaths", []):
        return False
    native = psutil.Process(owner["pid"])
    if native.create_time() != owner["birth"] or Path(native.cwd()) != work:
        return False
    if Path(native.exe()) != CLIENT or hashlib.sha256(CLIENT.read_bytes()).hexdigest() != PIN:
        return False
    parent = psutil.Process(os.getppid())
    for _ in range(8):
        if parent.pid == native.pid:
            return True
        parent = parent.parent()
        if parent is None:
            break
    return False
