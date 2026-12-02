#!/usr/bin/env python3
"""Private fixed strace shim: retain full network audit, add file-open metadata."""

import os
import sys

NETWORK = "trace=connect,sendto,sendmsg,sendmmsg"


def arguments(argv):
    if argv.count(NETWORK) != 1 or "--" not in argv or "-P" in argv:
        raise ValueError("unexpected audited tracer invocation")
    result = list(argv)
    result[result.index(NETWORK)] += ",openat,openat2"
    return ["-y", *result]  # Resolve directory-fd paths without reading file contents.


if __name__ == "__main__":
    os.execv("/usr/bin/strace", ["/usr/bin/strace", *arguments(sys.argv[1:])])
