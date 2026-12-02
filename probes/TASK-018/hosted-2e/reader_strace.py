"""Probe-only raw read/write ordering; original network audit remains mandatory."""
import os
import resource
import sys

values = list(sys.argv[1:])
index = values.index("trace=connect,sendto,sendmsg,sendmmsg")
values[index] += ",read,readv,write,writev,close,process"
resource.setrlimit(resource.RLIMIT_FSIZE, (16 * 1024 * 1024,) * 2)
os.execv("/usr/bin/strace", ["/usr/bin/strace", "-ttt", "-yy", "-e", "raw=read,readv,write,writev", *values])
