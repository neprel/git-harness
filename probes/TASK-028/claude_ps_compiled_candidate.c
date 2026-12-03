/* Probe-only exact pinned ps argv, real same-UID known-PID kernel birth. */
#include <errno.h>
#include <limits.h>
#include <locale.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <libproc.h>

int main(int argc, char **argv) {
    if (argc != 5 || strcmp(argv[1], "-o") || strcmp(argv[2], "lstart=") ||
        strcmp(argv[3], "-p") || !*argv[4] ||
        strspn(argv[4], "0123456789") != strlen(argv[4])) return 2;
    errno = 0;
    long pid = strtol(argv[4], NULL, 10);
    if (errno || pid <= 1 || pid > INT_MAX) return 2;
    struct proc_bsdinfo before = {0}, after = {0};
    if (proc_pidinfo((int)pid, PROC_PIDTBSDINFO, 0, &before, sizeof(before)) != sizeof(before) ||
        before.pbi_ruid != getuid() || !before.pbi_start_tvsec) return 1;
    time_t seconds = (time_t)before.pbi_start_tvsec;
    if (seconds <= 0 || (uint64_t)seconds != before.pbi_start_tvsec) return 1;
    struct tm utc;
    char token[64];
    if (!gmtime_r(&seconds, &utc) || !setlocale(LC_TIME, "C") ||
        !strftime(token, sizeof(token), "%c", &utc)) return 1;
    if (proc_pidinfo((int)pid, PROC_PIDTBSDINFO, 0, &after, sizeof(after)) != sizeof(after) ||
        after.pbi_ruid != getuid() || after.pbi_start_tvsec != before.pbi_start_tvsec ||
        after.pbi_start_tvusec != before.pbi_start_tvusec) return 1;
    return puts(token) == EOF ? 1 : 0;
}
