"""Ordinary C/UTC representation control only; not a Native field replacement."""

import calendar
import datetime
import json
import locale
import os
import time


def token(birth):
    value = datetime.datetime.fromtimestamp(int(birth), datetime.UTC)
    weekday = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[value.weekday()]
    month = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
    return (
        f"{weekday} {month[value.month - 1]} {value.day:2d} "
        f"{value.hour:02d}:{value.minute:02d}:{value.second:02d} {value.year:04d}"
    )


def main():
    locale.setlocale(locale.LC_TIME, "C")
    count = 0
    # TZ is modified only inside this disposable Python probe process.
    for timezone in ("UTC", "America/Los_Angeles", "Europe/Moscow"):
        os.environ["TZ"] = timezone
        time.tzset()
        for year in (1970, 1999, 2000, 2024, 2038, 2100):
            for month in range(1, 13):
                for day in (1, 9, 10, calendar.monthrange(year, month)[1]):
                    for hour, minute, second in ((0, 0, 0), (23, 59, 59)):
                        birth = datetime.datetime(
                            year, month, day, hour, minute, second, tzinfo=datetime.UTC
                        ).timestamp()
                        for fraction in (0, 0.999999):
                            value = birth + fraction
                            # Apple ps lstarted uses tv_sec and strftime %c/localtime;
                            # Native forces LC_ALL=C and TZ=UTC before that call.
                            expected = time.strftime("%c", time.gmtime(int(value)))
                            assert token(value) == expected
                            count += 1
    print(
        json.dumps(
            {
                "date_time_zone_fraction_controls": count,
                "locale": "C",
                "matches_C_strftime_c_gmtime": True,
                "day_padding_and_whole_second_truncation": True,
                "native_client_invocations": 0,
                "scope": "representation only; no fallback for missing Native procStart authorized",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
