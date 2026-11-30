#!/workspace/works/.venv/bin/python
"""Test-only strace argument extension; raw reads expose counts, never buffers."""

import os
import resource
import sys


def arguments(values):
    values = list(values)
    index = values.index("trace=connect,sendto,sendmsg,sendmmsg")
    values[index] += ",read,close,process"
    return ["/usr/bin/strace", "-ttt", "-yy", "-e", "raw=read", *values]


def main():
    command = arguments(sys.argv[1:])
    # Bounds both the trace and any fixture descendant file; this one synthetic
    # turn is far below 16MiB. A limit hit fails the observation, never truncates
    # a passing audit silently.
    resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024))
    os.execv(command[0], command)


if __name__ == "__main__":
    main()
