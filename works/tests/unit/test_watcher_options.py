"""Public defaults reach the actual normalized watcher configuration."""

import pytest

from git_harness.cli import build_parser, main
from git_harness.commands.watcher import WatchPaths, settings_from_args
from git_harness.errors import GitHarnessError

pytestmark = pytest.mark.unit


def settings(workspace, *options):
    args = build_parser().parse_args(["watcher", "--path", "tasks/**", *options])
    args.launch_directory = workspace.work
    return settings_from_args(args)


def test_omitted_defaults_are_used_by_the_worker(workspace):
    config = settings(workspace)
    assert config.events == ("created", "modified", "deleted", "moved")
    assert config.debounce == 10 and config.max_wait == 60
    assert config.check_interval == 30 and config.unavailable_timeout == 600
    assert config.timeout == 15 and config.message is None
    assert config.paths.ignores == () and config.paths.patterns == ("tasks/**",)


def test_explicit_overrides_and_semantic_numeric_normalization(workspace):
    config = settings(
        workspace,
        "--path",
        "other/**",
        "--ignore",
        "tasks/private/**",
        "--events",
        "moved,created",
        "--debounce",
        "250ms",
        "--max-wait",
        "2s",
        "--check-interval",
        "10ms",
        "--unavailable-timeout",
        "never",
        "--timeout",
        "3s",
        "--message",
        "Inspect 世界",
    )
    assert config.debounce == 0.25 and config.max_wait == 2 and config.check_interval == 0.01
    assert config.unavailable_timeout is None and config.timeout == 3
    assert config.message == "Inspect 世界" and config.events == ("moved", "created")
    assert config.paths.patterns == ("other/**", "tasks/**")
    assert (
        settings(workspace, "--debounce", "10000ms").configuration()
        == settings(workspace).configuration()
    )


def test_aliases_order_and_duplicates_produce_one_execution_configuration(workspace):
    one = settings(
        workspace, "--path", "other/**", "--path", "tasks/**", "--events", "moved,created"
    )
    two = settings(workspace, "--path", "./other/../other/**", "--events", "created,moved")
    assert one.configuration() == two.configuration()
    assert not {"name", "background", "log_file"} & one.configuration().keys()


@pytest.mark.parametrize("paths", [(), ("",), ("bad\x00path",), ("bad\ud800path",)])
def test_invalid_patterns_fail_before_native_monitoring(workspace, paths):
    with pytest.raises(GitHarnessError) as error:
        WatchPaths(workspace.work, paths)
    assert error.value.exit_code == 2


def test_missing_registration_is_not_reported_as_a_running_watcher(capsys):
    assert main(["watcher", "--path", "tasks/**", "--verbose"]) == 2
    assert "invalid_registration" in capsys.readouterr().err


def test_invalid_message_encoding_is_rejected_before_monitoring(workspace):
    with pytest.raises(GitHarnessError) as error:
        settings(workspace, "--message", "bad\ud800text")
    assert error.value.exit_code == 2


def test_log_exclusion_is_exact_and_not_part_of_duplicate_execution_identity(workspace):
    without_log = settings(workspace)
    with_log = settings(workspace, "--log-file", "tasks/./own.md")
    assert with_log.paths.own_log == workspace.work / "tasks/own.md"
    assert not with_log.paths.includes(workspace.work / "tasks/own.md")
    assert with_log.paths.includes(workspace.work / "tasks/other.md")
    assert without_log.paths.includes(workspace.work / "tasks/own.md")
    assert with_log.configuration() == without_log.configuration()
    assert (
        with_log.configuration() == settings(workspace, "--log-file", "another.log").configuration()
    )


def test_inactivity_is_optional_positive_and_normalized_in_configuration(workspace):
    assert settings(workspace).inactive_for is None
    one = settings(workspace, "--inactive-for", "1m")
    two = settings(workspace, "--inactive-for", "60000ms")
    assert one.inactive_for == 60 and one.configuration() == two.configuration()
    assert one.configuration()["inactive_for"] == 60
    assert (
        one.configuration()
        == settings(
            workspace, "--inactive-for", "1m", "--debounce", "2s", "--max-wait", "9s"
        ).configuration()
    )
    assert one.configuration() != settings(workspace).configuration()


@pytest.mark.parametrize("value", ["0", "-1s", "never", "nan", ""])
def test_invalid_inactivity_duration_fails_at_parser(workspace, value):
    with pytest.raises(SystemExit) as error:
        settings(workspace, "--inactive-for", value)
    assert error.value.code == 2
