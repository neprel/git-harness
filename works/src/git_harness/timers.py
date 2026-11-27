"""Bounded scheduling and a single pending timer notification."""

import hashlib
import json
import math
import os
import sys
import time
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from croniter import CroniterError, croniter

from .delivery import DeliveryStatus
from .session import invalid


def local_zone() -> tuple[ZoneInfo, str]:
    """Read system rules; a current fixed offset loses future DST transitions."""
    selected = os.environ.get("TZ")
    if selected is not None:
        selected = selected.removeprefix(":") or "UTC"
        try:
            return ZoneInfo(selected), selected
        except (ZoneInfoNotFoundError, ValueError):
            path = Path(selected)
            if not path.is_absolute():
                raise invalid("system TZ must identify available timezone rules") from None
    else:
        path = Path("/etc/localtime")
    try:
        raw = path.read_bytes()
        resolved = str(path.resolve())
        if "/zoneinfo/" in resolved:
            key = resolved.split("/zoneinfo/", 1)[1]
            return ZoneInfo(key), key
        with path.open("rb") as stream:
            zone = ZoneInfo.from_file(stream)
        return zone, "tzfile:" + hashlib.sha256(raw).hexdigest()
    except (OSError, ValueError, ZoneInfoNotFoundError):
        raise invalid("system local timezone rules unavailable; specify --timezone") from None


@dataclass(frozen=True)
class TimerSettings:
    cron: str | None
    every: float | None
    zone: ZoneInfo | None
    zone_key: str | None
    check_interval: float
    unavailable_timeout: float | None
    timeout: float
    message: str | None

    def configuration(self) -> dict:
        if self.cron:
            fields, nth = croniter.expand(self.cron)
            schedule = {
                "cron": fields,
                "nth": {str(k): sorted(v) for k, v in nth.items()},
                "timezone": self.zone_key,
            }
        else:
            schedule = {"every": self.every}
        return {
            **schedule,
            "check_interval": self.check_interval,
            "unavailable_timeout": self.unavailable_timeout,
            "timeout": self.timeout,
            "message": self.message,
        }


def settings_from_args(args) -> TimerSettings:
    if args.message is not None:
        try:
            args.message.encode("utf-8")
        except UnicodeError:
            raise invalid("timer message must contain valid UTF-8 text") from None
    zone, key = None, None
    if args.cron:
        zone, key = (ZoneInfo(args.timezone), args.timezone) if args.timezone else local_zone()
    return TimerSettings(
        args.cron,
        args.every,
        zone,
        key,
        args.check_interval,
        args.unavailable_timeout,
        args.timeout,
        args.message,
    )


class IntervalSchedule:
    def __init__(self, seconds: float, elapsed: float, wall: datetime):
        self.seconds, self.anchor, self.wall = seconds, elapsed, wall.astimezone(UTC)
        self.index = 1
        try:
            self.wall + timedelta(seconds=seconds)
            if not math.isfinite(elapsed + seconds) or elapsed + seconds <= elapsed:
                raise ValueError
        except (ValueError, OverflowError):
            raise invalid("interval cannot be represented by this runtime clock") from None

    def due(self, elapsed: float, wall: datetime) -> datetime | None:
        if elapsed < self.anchor + self.index * self.seconds:
            return None
        index = max(self.index, math.floor((elapsed - self.anchor) / self.seconds))
        self.index = index + 1
        return self.wall + timedelta(seconds=index * self.seconds)

    def wait(self, elapsed: float, wall: datetime) -> float:
        return max(0, self.anchor + self.index * self.seconds - elapsed)


class CronSchedule:
    def __init__(self, expression: str, zone: ZoneInfo, wall: datetime):
        self.expression, self.zone = expression, zone
        self.next = self._next(wall.astimezone(UTC))

    def _next(self, wall: datetime) -> datetime:
        try:
            result = croniter(self.expression, wall.astimezone(self.zone)).get_next(datetime)
            result = result.astimezone(UTC)
            if result <= wall:
                raise ValueError
            return result
        except (CroniterError, ValueError, OverflowError):
            raise invalid("cron has no representable next scheduled instant") from None

    def due(self, elapsed: float, wall: datetime) -> datetime | None:
        wall = wall.astimezone(UTC)
        if wall < self.next:
            return None
        try:
            previous = croniter(self.expression, wall.astimezone(self.zone)).get_prev(datetime)
            previous = previous.astimezone(UTC)
        except (CroniterError, ValueError, OverflowError):
            raise invalid("cron has no representable scheduled instant") from None
        due = max(self.next, previous) if previous <= wall else self.next
        self.next = self._next(wall)
        return due

    def wait(self, elapsed: float, wall: datetime) -> float:
        return max(0, (self.next - wall.astimezone(UTC)).total_seconds())


class TimerRuntime:
    def __init__(
        self,
        settings: TimerSettings,
        session,
        *,
        clock=time.monotonic,
        wall=lambda: datetime.now(UTC),
        sleep=time.sleep,
        verbose=False,
        quiet=False,
    ):
        self.settings, self.session = settings, session
        self.clock, self.wall, self.sleep = clock, wall, sleep
        self.verbose, self.quiet = verbose, quiet
        self.pending = None
        self.retry_at = 0
        self.schedule = None

    def initialize(self) -> None:
        elapsed, wall = self.clock(), self.wall()
        self.schedule = (
            CronSchedule(self.settings.cron, self.settings.zone, wall)
            if self.settings.cron
            else IntervalSchedule(self.settings.every, elapsed, wall)
        )
        self.session.check()
        self.next_check = self.clock() + self.settings.check_interval
        if self.verbose:
            print("warning: verbose timer output includes message payloads", file=sys.stderr)

    def tick(self) -> None:
        elapsed, wall = self.clock(), self.wall()
        due = self.schedule.due(elapsed, wall)
        if due is not None:
            self.pending = due
            if not self.quiet:
                print("tick: 1 pending notification", flush=True)
        if elapsed >= self.next_check:
            self.session.check()
            self.next_check = self.clock() + self.settings.check_interval
        if self.pending is None or elapsed < self.retry_at:
            return
        event = {
            "event": "timer.tick",
            "timestamp": self.pending.isoformat().replace("+00:00", "Z"),
        }
        if self.settings.message is not None:
            event["message"] = self.settings.message
        payload = json.dumps(event, ensure_ascii=False)
        if self.verbose:
            print(payload, flush=True)
        result = self.session.send(payload)
        if result.status == DeliveryStatus.ACCEPTED:
            self.pending = None
            self.retry_at = 0
        else:
            self.retry_at = self.clock() + self.settings.check_interval
        if not self.quiet:
            print(f"send: {result.status} via {result.transport or 'none'}", flush=True)

    def run(self, record=None) -> None:
        while True:
            self.tick()
            elapsed, wall = self.clock(), self.wall()
            wait = min(1.0, self.schedule.wait(elapsed, wall), max(0, self.next_check - elapsed))
            if self.pending is not None:
                wait = min(wait, max(0, self.retry_at - elapsed))
            self.sleep(wait)
