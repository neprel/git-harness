"""Observe actual duplicate launch admission after a controlled discovery refusal."""

import json
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path.cwd()))
import pytest

from git_harness import launch
from git_harness.harnesses.base import Capability, DiscoverResult, Unsupported
from git_harness.session import process_alive

facts = {"positive_owned_observations": 0, "plans": 0, "native_children": 0}
original_spawn = subprocess.Popen


class Observe:
    def pytest_collection_modifyitems(self, items):
        actual = items[0].module.RunHarness.discover
        program = items[0].module.PROGRAM

        def refused(adapter, request):
            result = actual(adapter, request)
            if isinstance(result, DiscoverResult):
                assert process_alive(result.session.owner.process) is True
                facts["positive_owned_observations"] += 1
                return Unsupported(Capability.DISCOVER, "controlled original recognizer refusal")
            return result

        def spawn(argv, **kwargs):
            child = original_spawn(argv, **kwargs)
            if len(argv) == 4 and argv[1] == str(program):
                facts["native_children"] += 1
            return child

        items[0].module.RunHarness.discover = refused
        launch.subprocess = SimpleNamespace(
            Popen=spawn,
            SubprocessError=subprocess.SubprocessError,
            TimeoutExpired=subprocess.TimeoutExpired,
        )

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        result = yield
        report = result.get_result()
        if report.when == "call":
            _, adapter, _ = item.funcargs["context"]
            facts["plans"] = len(adapter.requests)
            match = re.search(r"assert ([01]) == 6", report.longreprtext) if report.failed else None
            facts["observed_relaunch_exit"] = int(match[1]) if match else None


code = pytest.main(
    [
        "-q",
        "--no-cov",
        "tests/integration/test_run_command.py::test_confirmed_live_session_blocks_concurrent_launch_and_allows_child_init",
    ],
    plugins=[Observe()],
)
print(json.dumps(facts, sort_keys=True))
assert (
    code == 1
    and facts["positive_owned_observations"] > 0
    and facts["plans"] > 1
    and facts["native_children"] == 2
    and facts["observed_relaunch_exit"] in (0, 1)
)
