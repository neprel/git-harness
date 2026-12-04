"""Module-local Mac Intel expectation inputs over ordinary Linux ARM fake tests."""
import platform
import sys
from types import SimpleNamespace

import pytest

assert (sys.platform, platform.machine()) == ('linux', 'aarch64'), 'ordinary Linux ARM fixture only'

class Model:
    def pytest_collection_modifyitems(self, items):
        for item in items:
            item.module.sys = SimpleNamespace(platform='darwin', executable=sys.executable)
            item.module.platform = SimpleNamespace(system=lambda: 'Darwin', machine=lambda: 'x86_64')

nodes = [
    'tests/integration/test_interfaces.py::test_native_capabilities_match_the_verified_platform',
    'tests/integration/test_pi_public.py::test_public_probe_read_and_uncertain_send_use_existing_view',
    'tests/unit/test_activation.py::test_only_native_opencode_wiring_opts_into_enrollment_on_linux',
    'tests/unit/test_antigravity_history.py::test_candidate_bytes_are_not_an_installer_or_an_advertised_native_capability',
    'tests/unit/test_antigravity_write.py::test_writer_origin_projection_old_history_and_offline_probe',
]
raise SystemExit(pytest.main([*nodes, '-o', 'addopts=', '-q'], plugins=[Model()]))
