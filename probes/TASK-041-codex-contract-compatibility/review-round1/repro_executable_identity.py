"""Reviewer diagnostic: executable facts must agree with selected entry argv."""
import pytest
from git_harness.errors import GitHarnessError
from git_harness.harnesses.codex import registration, probe
from tests.unit.test_codex_registration import startup
from tests.unit.test_codex_probe import owned


def test_embedded_start_refuses_different_actual_executable(startup):
    other = startup.executable.with_name("different-actual-executable")
    other.write_bytes(b"different regular executable identity")
    other.chmod(0o700)
    startup.parent.exe = lambda: str(other)
    assert startup.parent.cmdline()[0] != str(other)
    with pytest.raises(GitHarnessError):
        registration.register_start(startup.request)


def test_owned_capture_refuses_different_actual_executable(owned):
    original = owned.facts
    other = original[2].with_name("different-actual-executable")
    other.write_bytes(b"different regular executable identity")
    other.chmod(0o700)
    changed = (*original[:2], other, *original[3:])
    assert changed[3][0] != str(other)
    # Same registered PID/birth/UID/cwd and visible pane; only actual exe disagrees.
    from unittest.mock import patch
    with patch.object(registration, "_snapshot", return_value=changed):
        assert probe.capture_owned(owned.request, owned.transport) is None
