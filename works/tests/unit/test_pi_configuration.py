"""Private Pi resource installation, without loading the native SDK."""

from dataclasses import replace

import pytest

from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import ConfigureRequest
from git_harness.harnesses.pi import configuration
from git_harness.invocation import installed_invocation

pytestmark = pytest.mark.unit


@pytest.fixture
def configuration_request(workspace):
    return ConfigureRequest(
        workspace.work,
        workspace.work,
        workspace.environment,
        installed_invocation(module="git_harness"),
    )


def test_extension_is_rendered_selectively_and_repeated_install_is_readonly(configuration_request):
    path = configuration_request.config_directory / ".pi/extensions/git-harness.ts"
    settings = configuration_request.config_directory / ".pi/settings.json"
    settings.parent.mkdir(parents=True)
    settings.write_text('{"user":"unchanged"}')
    result = configuration.configure(configuration_request)
    raw = path.read_bytes()
    assert raw.startswith(configuration.SIGNATURE)
    assert b"__GIT_HARNESS_HELPER__" not in raw and b"harnesses.pi.registration" in raw
    assert settings.read_text() == '{"user":"unchanged"}'
    before = raw, path.stat().st_mtime_ns
    configuration.configure(configuration_request)
    assert (path.read_bytes(), path.stat().st_mtime_ns) == before
    assert any(
        "installed native package/entry" in warning and "uncertain" in warning
        for warning in result.warnings
    )


def test_dry_run_does_not_install_or_replace_user_code(configuration_request):
    path = configuration_request.config_directory / ".pi/extensions/git-harness.ts"
    configuration.configure(replace(configuration_request, dry_run=True))
    assert not path.exists()
    path.parent.mkdir(parents=True)
    path.write_text("// user-owned extension")
    with pytest.raises(GitHarnessError):
        configuration.configure(configuration_request)
    assert path.read_text() == "// user-owned extension"


def test_unverified_python_helper_is_refused_before_write(configuration_request):
    with pytest.raises(GitHarnessError):
        configuration.configure(replace(configuration_request, executable=("unverified-python",)))
    assert not (configuration_request.config_directory / ".pi").exists()
