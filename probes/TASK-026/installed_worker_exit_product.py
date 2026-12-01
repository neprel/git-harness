"""One installed-source/capability precheck shared by preparation and Native driver."""

import hashlib
import json
from pathlib import Path

CODE = (
    "import sys;sys.path.insert(0,'/workspace/probes/TASK-026');"
    "from installed_worker_exit_product import verify;"
    "print(__import__('json').dumps(verify()))"
)


def verify():
    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Capability

    package = Path(git_harness.__file__).parent
    assert "site-packages" in package.parts
    workspace = Path("/workspace")
    manifest = json.loads(
        (workspace / "probes/TASK-026/worker-exit-corrected-native-manifest.json").read_text()
    )
    checked = 0
    for name, digest in manifest["inputs"].items():
        if name.startswith("works/src/git_harness/"):
            actual = package / Path(name).relative_to("works/src/git_harness")
            assert hashlib.sha256(actual.read_bytes()).hexdigest() == digest, name
            checked += 1
    capabilities = HARNESSES["antigravity"].capabilities
    assert capabilities.supported == {Capability.CONFIGURE}
    assert capabilities.tested_versions == ("1.5.20",)
    return {
        "installed_product_source_verified": True,
        "configuration_only": True,
        "source_files_verified": checked,
        "native_executions": 0,
    }
