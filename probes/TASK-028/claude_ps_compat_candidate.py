"""Probe-only pinned ps argv compatibility; real known-PID kernel birth, no Native."""

import datetime
import math
import os
import sys

import psutil


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if (
        len(argv) != 4
        or argv[:3] != ["-o", "lstart=", "-p"]
        or not argv[3].isascii()
        or not argv[3].isdecimal()
        or not 1 < int(argv[3]) <= 2147483647
    ):
        return 2
    pid = int(argv[3])
    try:
        process = psutil.Process(pid)
        if process.uids().real != os.getuid():
            return 1
        birth = process.create_time()
        if not math.isfinite(birth) or birth <= 0:
            return 1
        value = datetime.datetime.fromtimestamp(int(birth), datetime.UTC)
        weekday = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[value.weekday()]
        month = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
        text = (
            f"{weekday} {month[value.month - 1]} {value.day:2d} "
            f"{value.hour:02d}:{value.minute:02d}:{value.second:02d} {value.year:04d}"
        )
        # Fresh Process avoids psutil's per-object birth cache on the second read.
        current = psutil.Process(pid)
        if current.uids().real != os.getuid() or current.create_time() != birth:
            return 1
    except (OSError, ValueError, OverflowError, psutil.Error):
        return 1
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
