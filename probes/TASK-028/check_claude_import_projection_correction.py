"""R1 correction: actual imported main projects optional facts before cleanup."""

import contextlib
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

assert Path.cwd().name == "works" and sys.platform == "darwin"
sys.path.insert(0, str(Path.cwd()))
from tests.native.claude import import_controller as imported  # noqa: E402

events = []
instances = []


class Ordinary:
    def __init__(self):
        self.state = {}
        self.phase = "import"
        self.home = Path("/not-read-by-this-control")
        self.target = SimpleNamespace(launch_directory=Path("/ordinary-private-work"))
        self._failure_native = None
        self._failure_frame = {"composer_prompt_form": 2, "composer_lower_form": 2}
        instances.append(self)

    def run(self):
        events.append("run")
        raise RuntimeError("controlled ordinary imported failure")

    def project_failed_metadata(self):
        events.append("project")
        imported.base.Scenario.project_failed_metadata(self)

    def cleanup(self):
        events.append("cleanup")


def forbidden(*args, **kwargs):
    raise AssertionError("no prepublication file reads")


with (
    patch.object(imported, "ImportedScenario", Ordinary),
    patch.object(imported.base.os, "open", forbidden),
    contextlib.redirect_stdout(io.StringIO()) as stdout,
):
    code = imported.main()
actual = json.loads(stdout.getvalue())
assert code == 1 and actual["result"] == "failed"
assert events == ["run", "project", "cleanup"]
projected = actual["failure_observation"]
assert projected["native_metadata_pid_known"] is False
assert projected["native_metadata_read"] is False
assert projected["composer_prompt_form"] == 2
print(
    json.dumps(
        {
            "actual_import_main_exit": code,
            "actual_call_order": events,
            "required_failure_projector_called": True,
            "actual_failure_projection_present": True,
            "actual_projector_exported_zero_reads": projected["native_metadata_read"] is False,
            "actual_projector_preserved_cached_frame": True,
            "Native_invocations": 0,
        },
        indent=2,
    )
)
