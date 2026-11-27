"""Run with a specific isolated croniter version; emits only synthetic instants."""
import json
from datetime import UTC, datetime
from importlib.metadata import version
from zoneinfo import ZoneInfo

from croniter import croniter

rows = []
for zone, expression, base in (
    ('Europe/Berlin', '30 2 * * *', '2026-03-28T23:00:00+00:00'),
    ('Europe/Berlin', '30 2 * * *', '2026-10-24T22:00:00+00:00'),
    ('America/New_York', '30 1 * * *', '2026-11-01T04:00:00+00:00'),
):
    cursor = croniter(expression, datetime.fromisoformat(base).astimezone(ZoneInfo(zone)))
    values = [cursor.get_next(datetime).astimezone(UTC).isoformat() for _ in range(4)]
    rows.append({'zone': zone, 'expression': expression, 'base': base, 'next_utc': values})
print(json.dumps({'croniter': version('croniter'), 'rows': rows}, indent=2))
