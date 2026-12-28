"""Scheduled instants, monotonic timing and bounded catch-up with independent clocks."""

import json
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from git_harness.cli import build_parser
from git_harness.delivery import DeliveryResult, DeliveryStatus
from git_harness.errors import GitHarnessError
from git_harness.timers import (
    CronSchedule,
    IntervalSchedule,
    TimerRuntime,
    TimerSettings,
    load_zone,
    local_zone,
    settings_from_args,
)

pytestmark = pytest.mark.unit


def instant(value):
    return datetime.fromisoformat(value).astimezone(UTC)


def test_interval_first_tick_coalesces_without_replaying_and_ignores_wall_jumps(fake_clock):
    schedule = IntervalSchedule(60, fake_clock.monotonic(), fake_clock.now())
    fake_clock.jump_wall(86400)
    assert schedule.due(0, fake_clock.now()) is None
    assert schedule.wait(0, fake_clock.now()) == 60
    assert schedule.due(59.9, fake_clock.now()) is None
    assert schedule.due(60, fake_clock.now()) == instant("2026-01-01T00:01:00Z")
    assert schedule.due(60, fake_clock.now()) is None
    assert schedule.due(60 * 1000000 + 30, fake_clock.now()) == (
        instant("2026-01-01T00:00:00Z") + timedelta(minutes=1000000)
    )
    assert schedule.wait(60 * 1000000 + 30, fake_clock.now()) == 30
    assert schedule.due(60 * 1000000 + 30, fake_clock.now()) is None


@pytest.mark.parametrize("seconds", [1e300, 1e-100])
def test_unrepresentable_interval_refuses_before_worker_publication(seconds, fake_clock):
    with pytest.raises(GitHarnessError) as error:
        IntervalSchedule(seconds, 1000000, fake_clock.now())
    assert error.value.exit_code == 2


def test_fractional_interval_and_nonzero_monotonic_anchor(fake_clock):
    schedule = IntervalSchedule(0.25, 123.5, fake_clock.now())
    assert schedule.due(123.749, fake_clock.now()) is None
    assert schedule.due(123.75, fake_clock.now()) == fake_clock.now() + timedelta(seconds=0.25)
    assert schedule.due(124.5, fake_clock.now()) == fake_clock.now() + timedelta(seconds=1)


def test_cron_starts_at_next_match_and_coalesces_exact_match_without_replay():
    schedule = CronSchedule("* * * * *", ZoneInfo("UTC"), instant("2026-01-01T00:00:00Z"))
    assert schedule.next == instant("2026-01-01T00:01:00Z")
    assert schedule.due(0, instant("2026-01-01T00:00:59Z")) is None
    assert schedule.wait(0, instant("2026-01-01T00:00:59Z")) == 1
    assert schedule.due(0, instant("2030-01-01T00:00:00Z")) == instant("2030-01-01T00:00:00Z")
    assert schedule.next == instant("2030-01-01T00:01:00Z")
    assert schedule.due(0, instant("2030-01-01T00:00:00Z")) is None
    assert schedule.due(0, instant("2029-01-01T00:00:00Z")) is None
    assert schedule.due(0, instant("2030-01-01T00:02:15Z")) == instant("2030-01-01T00:02:00Z")


@pytest.mark.parametrize(
    "zone,expression,start,expected",
    [
        (
            "Europe/Berlin",
            "30 2 * * *",
            "2026-03-28T23:00:00Z",
            ["2026-03-29T01:00:00Z", "2026-03-30T00:30:00Z"],
        ),
        (
            "Europe/Berlin",
            "30 2 * * *",
            "2026-10-24T22:00:00Z",
            ["2026-10-25T00:30:00Z", "2026-10-25T01:30:00Z", "2026-10-26T01:30:00Z"],
        ),
        (
            "America/New_York",
            "30 1 * * *",
            "2026-11-01T04:00:00Z",
            ["2026-11-01T05:30:00Z", "2026-11-01T06:30:00Z", "2026-11-02T06:30:00Z"],
        ),
        ("Asia/Kathmandu", "0 0 * * *", "2026-01-01T00:00:00Z", ["2026-01-01T18:15:00Z"]),
    ],
)
def test_cron_dst_and_nonwhole_hour_offsets_use_distinct_scheduled_utc_instants(
    zone, expression, start, expected
):
    schedule = CronSchedule(expression, ZoneInfo(zone), instant(start))
    for value in expected:
        due = instant(value)
        assert schedule.next == due
        assert schedule.due(0, due - timedelta(microseconds=1)) is None
        assert schedule.due(0, due) == due
        assert schedule.due(0, due) is None


def test_leap_day_and_impossible_cron_fail_bounded():
    base = instant("2026-01-01T00:00:00Z")
    assert CronSchedule("0 0 29 2 *", ZoneInfo("UTC"), base).next == instant("2028-02-29T00:00:00Z")
    with pytest.raises(GitHarnessError) as error:
        CronSchedule("0 0 31 2 *", ZoneInfo("UTC"), base)
    assert error.value.exit_code == 2


def test_local_timezone_uses_full_iana_rules_and_empty_tz_is_utc(monkeypatch):
    monkeypatch.setenv("TZ", ":America/New_York")
    zone, key = local_zone()
    assert zone.key == "America/New_York" and key.startswith("tzif:")
    assert datetime(2026, 1, 1, tzinfo=zone).utcoffset() == timedelta(hours=-5)
    assert datetime(2026, 7, 1, tzinfo=zone).utcoffset() == timedelta(hours=-4)
    monkeypatch.setenv("TZ", "")
    assert local_zone()[1] == load_zone("UTC")[1]
    monkeypatch.setenv("TZ", "invalid-local-zone")
    with pytest.raises(GitHarnessError):
        local_zone()


def settings(workspace, monkeypatch, options):
    args = build_parser().parse_args(["timer", *options])
    args.launch_directory = workspace.work
    monkeypatch.setenv("TZ", "America/New_York")
    return settings_from_args(args)


def test_settings_defaults_ignored_interval_zone_and_equivalent_cron_normalization(
    workspace, monkeypatch
):
    args = settings(workspace, monkeypatch, ["--every", "1m"])
    assert (args.every, args.cron, args.zone, args.message) == (60, None, None, None)
    assert (args.check_interval, args.unavailable_timeout, args.timeout) == (30, 600, 15)
    assert (
        args.configuration()
        == settings(
            workspace, monkeypatch, ["--every", "60s", "--timezone", "Asia/Kathmandu"]
        ).configuration()
    )
    one = settings(workspace, monkeypatch, ["--cron", "0 0 * * mon"])
    two = settings(
        workspace, monkeypatch, ["--cron", "0   0 * * 1", "--timezone", "America/New_York"]
    )
    assert one.configuration() == two.configuration()
    assert one.zone.key == "America/New_York"
    different = settings(workspace, monkeypatch, ["--cron", "0 0 * * 1", "--timezone", "UTC"])
    assert different.configuration() != one.configuration()


@pytest.mark.parametrize(
    "options",
    [
        ["--every", "0s"],
        ["--cron", "R * * * *"],
        ["--cron", "* * * * * *"],
        ["--cron", "* * * * *", "--every", "1s"],
        ["--cron", "* * * * *", "--timezone", "bad-zone"],
    ],
)
def test_invalid_schedules_rejected_by_parser(options):
    with pytest.raises(SystemExit) as error:
        build_parser().parse_args(["timer", *options])
    assert error.value.code == 2


class Session:
    def __init__(self):
        self.checks = 0
        self.sent = []
        self.result = DeliveryResult(DeliveryStatus.ACCEPTED, "synthetic", "fake")

    def check_owner(self):
        pass

    def check(self):
        self.checks += 1

    def send(self, payload):
        self.sent.append(json.loads(payload))
        return self.result


def runtime(fake_clock, *, message=None, verbose=False, quiet=False):
    config = TimerSettings(None, 60, None, None, 30, 600, 15, message)
    session = Session()
    result = TimerRuntime(
        config,
        session,
        clock=fake_clock.monotonic,
        wall=fake_clock.now,
        sleep=fake_clock.sleep,
        verbose=verbose,
        quiet=quiet,
    )
    result.initialize()
    return result, session


def test_runtime_first_tick_optional_utf8_message_and_no_idle_event(fake_clock):
    timer, session = runtime(fake_clock, message="Проверь задачи")
    timer.tick()
    assert session.sent == [] and session.checks == 1
    fake_clock.advance(30)
    timer.tick()
    assert session.checks == 2 and session.sent == []
    fake_clock.advance(30)
    timer.tick()
    assert session.sent == [
        {"event": "timer.tick", "timestamp": "2026-01-01T00:01:00Z", "message": "Проверь задачи"}
    ]
    assert timer.pending is None
    timer.tick()
    assert len(session.sent) == 1


def test_pending_tick_is_one_latest_instant_and_retries_only_at_check_interval(fake_clock):
    timer, session = runtime(fake_clock)
    session.result = DeliveryResult(DeliveryStatus.DEFERRED, "busy")
    fake_clock.advance(60)
    timer.tick()
    assert timer.pending == instant("2026-01-01T00:01:00Z")
    fake_clock.advance(29)
    timer.tick()
    assert len(session.sent) == 1
    fake_clock.advance(3601)
    timer.tick()
    assert len(session.sent) == 2 and timer.pending == instant("2026-01-01T01:01:00Z")
    session.result = DeliveryResult(DeliveryStatus.ACCEPTED, "ready")
    fake_clock.advance(30)
    timer.tick()
    assert timer.pending is None
    assert session.sent[-1] == {"event": "timer.tick", "timestamp": "2026-01-01T01:02:00Z"}


def test_verbose_omits_payload_and_quiet_suppresses_routine_output(fake_clock, capsys):
    timer, session = runtime(fake_clock, verbose=True, message="test payload")
    assert capsys.readouterr().err == ""
    fake_clock.advance(60)
    timer.tick()
    output = capsys.readouterr()
    assert "test payload" not in output.out + output.err
    assert "Message sent." in output.out and "send: accepted" in output.out
    timer, session = runtime(fake_clock, quiet=True)
    fake_clock.advance(60)
    timer.tick()
    assert capsys.readouterr().out == ""


def test_runtime_loop_uses_bounded_sleeps_and_initializes_cron(fake_clock):
    session = Session()
    config = TimerSettings("* * * * *", None, ZoneInfo("UTC"), "UTC", 30, 600, 15, None)
    waits = []

    def sleep(seconds):
        assert 0 < seconds <= 1
        waits.append(seconds)
        fake_clock.advance(seconds)
        if len(waits) == 61:
            raise KeyboardInterrupt

    timer = TimerRuntime(
        config, session, clock=fake_clock.monotonic, wall=fake_clock.now, sleep=sleep
    )
    timer.initialize()
    with pytest.raises(KeyboardInterrupt):
        timer.run()
    assert len(session.sent) == 1


def test_invalid_utf8_message_refuses(workspace, monkeypatch):
    with pytest.raises(GitHarnessError) as error:
        settings(workspace, monkeypatch, ["--every", "1s", "--message", "\ud800"])
    assert error.value.exit_code == 2


def test_aliases_and_local_file_share_full_rules_not_current_offset(workspace, monkeypatch):
    import zoneinfo
    from pathlib import Path

    from git_harness import timers

    # A runner may expose aliases from different TZDB versions/encodings.
    # Equivalence here means the same resolved full rules, not matching names.
    rules = {
        name: next(
            Path(root) / name for root in zoneinfo.TZPATH if (Path(root) / name).is_file()
        ).read_bytes()
        for name in ("America/New_York", "America/Panama", "UTC")
    }
    controlled = workspace.root / "zones"
    for alias, original in {
        "America/New_York": "America/New_York",
        "US/Eastern": "America/New_York",
        "America/Panama": "America/Panama",
        "UTC": "UTC",
        "Etc/UTC": "UTC",
    }.items():
        path = controlled / alias
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(rules[original])
    monkeypatch.setattr(zoneinfo, "TZPATH", (str(controlled),))
    named, identity = load_zone("America/New_York")
    assert load_zone("US/Eastern")[1] == identity
    assert load_zone("UTC")[1] == load_zone("Etc/UTC")[1]
    assert load_zone("America/Panama")[1] != identity  # Same January offset, different DST.
    source = next(
        Path(root) / "America/New_York"
        for root in zoneinfo.TZPATH
        if (Path(root) / "America/New_York").is_file()
    )
    local = workspace.root / "localtime"
    local.write_bytes(source.read_bytes())
    monkeypatch.delenv("TZ", raising=False)
    monkeypatch.setattr(
        timers, "Path", lambda value: local if value == "/etc/localtime" else Path(value)
    )
    actual, fingerprint = local_zone()
    assert fingerprint == identity
    assert actual.utcoffset(datetime(2026, 7, 1)) == timedelta(hours=-4)
    monkeypatch.setenv("TZ", str(local))
    assert local_zone()[1] == identity
    alias = settings(workspace, monkeypatch, ["--cron", "* * * * *", "--timezone", "US/Eastern"])
    direct = settings(
        workspace, monkeypatch, ["--cron", "* * * * *", "--timezone", "America/New_York"]
    )
    assert alias.configuration() == direct.configuration()


def test_optional_tzdata_resource_fallback_and_unavailable_or_bad_rules(workspace, monkeypatch):
    import zoneinfo
    from pathlib import Path

    from git_harness import timers

    source = next(Path(root) / "UTC" for root in zoneinfo.TZPATH if (Path(root) / "UTC").is_file())
    root = workspace.root / "tzdata"
    root.mkdir()
    (root / "UTC").write_bytes(source.read_bytes())
    monkeypatch.setattr(zoneinfo, "TZPATH", ())
    monkeypatch.setattr(timers.resources, "files", lambda name: root)
    assert load_zone("UTC")[0].utcoffset(datetime(2026, 1, 1)) == timedelta(0)
    with pytest.raises(GitHarnessError):
        load_zone("unavailable")
    with pytest.raises(GitHarnessError):
        load_zone("../UTC")
    (root / "bad").write_bytes(b"TZif2" + b"\x00" * 5)
    with pytest.raises(GitHarnessError):
        load_zone("bad")
    monkeypatch.setenv("TZ", str(root / "bad"))
    with pytest.raises(GitHarnessError):
        local_zone()
    monkeypatch.setenv("TZ", str(root / "missing"))
    with pytest.raises(GitHarnessError):
        local_zone()


def test_initial_probe_delay_does_not_make_first_tick_immediate(fake_clock):
    timer, session = runtime(fake_clock)

    def check():
        fake_clock.advance(100)

    session.check = check
    timer.initialize()
    timer.tick()
    assert session.sent == []
    fake_clock.advance(60)
    timer.tick()
    assert session.sent[0]["timestamp"] == "2026-01-01T00:02:40Z"


@pytest.mark.parametrize("seconds", [0.0000001, 0.00000051, 0.0000009])
def test_submicrosecond_intervals_coalesce_unique_utc_instants_without_phase_drift(seconds):
    anchor = instant("2026-01-01T00:00:00Z")
    schedule = IntervalSchedule(seconds, 0, anchor)
    due = [schedule.due(index * seconds, anchor) for index in range(1, 101)]
    represented = [value for value in due if value is not None]
    assert len(represented) < 100 and len(represented) == len(set(represented))
    assert represented == sorted(represented) and represented[0] > anchor
    assert represented[-1] <= anchor + timedelta(seconds=100 * seconds)
    assert schedule.index >= 100


def test_original_owner_health_is_checked_during_one_hour_idle_wait_without_early_probe(fake_clock):
    session = Session()
    settings = TimerSettings(None, 3600, None, None, 3600, 600, 15, None)
    calls = []

    def health():
        calls.append(fake_clock.monotonic())
        if fake_clock.monotonic() >= 2:
            raise RuntimeError("original owner ended")

    session.check_owner = health
    timer = TimerRuntime(
        settings,
        session,
        clock=fake_clock.monotonic,
        wall=fake_clock.now,
        sleep=fake_clock.sleep,
    )
    timer.initialize()
    with pytest.raises(RuntimeError, match="original owner ended"):
        timer.run()
    assert calls == [0, 1, 2]
    assert session.checks == 1 and session.sent == [] and timer.next_check == 3600


def test_timer_requires_schedule_at_execution_except_remove():
    from git_harness.cli import main

    assert main(["timer"]) == 2
    parsed = build_parser().parse_args(["timer", "--remove", "saved"])
    assert parsed.remove == "saved" and parsed.cron is None and parsed.every is None


def test_long_check_may_admit_inflight_then_latest_without_replaying_backlog(fake_clock):
    timer, session = runtime(fake_clock)
    checked = session.check
    idle_markers = []

    def delayed_check():
        checked()
        fake_clock.advance(3615)
        idle_markers.append(fake_clock.now())  # Mid-interval, not a due instant.
        fake_clock.advance(15)

    session.check = delayed_check
    fake_clock.advance(60)
    timer.tick()  # due was computed at60, before the long readiness check.
    assert session.sent == [{"event": "timer.tick", "timestamp": "2026-01-01T00:01:00Z"}]
    assert timer.pending is None and fake_clock.monotonic() == 3690
    timer.tick()  # Coalesce directly to latest3660, not every missed interval.
    assert session.sent == [
        {"event": "timer.tick", "timestamp": "2026-01-01T00:01:00Z"},
        {"event": "timer.tick", "timestamp": "2026-01-01T01:01:00Z"},
    ]
    assert idle_markers == [instant("2026-01-01T01:01:15Z")]
    assert all(instant(event["timestamp"]) < idle_markers[0] for event in session.sent)
    timer.tick()
    assert len(session.sent) == 2 and timer.pending is None
