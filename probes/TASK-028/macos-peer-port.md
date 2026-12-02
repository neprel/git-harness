# TASK-028 Darwin peer PID/UID port — developer/1

This coherent source checkpoint changes only existing local peer readers in
Codex, OpenCode and Pi, plus their existing focused proofs. It enables no
native platform capability, starts no harness and changes no public protocol.

Each helper keeps the original Linux SO_PEERCRED path byte-for-byte and adds a
Darwin branch using public getpeereid via stdlib ctypes, followed by
SOL_LOCAL/LOCAL_PEERPID getsockopt. The UID/GID C types and return type are explicit;
a failed query raises the actual OS error. Kernel peer PID is not inferred from
caller state. No manual parsing of opaque audit_token_t, new dependency, generic
peer framework or process census is used. The Darwin socket option is defined
in [Apple's public header](https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/bsd/sys/un.h).

Existing Unix socket/framing tests now exercise actual Darwin peer APIs instead
of substituting fake peer tuples. Three additional real private Python child
servers verify that each helper returns the server child's PID and current UID,
not the calling process PID. Existing foreign PID/UID refusals still pass.
[148 affected controls](macos-peer-controls.log) PASS3.40s/Ruff6 on macOS ARM64;
[scope facts](macos-peer-controls.json) confirm the entire three original modules
are AST-identical after removing only Darwin branches and ctypes/sys imports.
These are real OS/synthetic protocol checks, not actual Mac client acceptance.
No local native client, installed user profile or credential was used.

The independent first Intel Python isolation run is already SUCCESS, exact
31e86c8aec59613e350e7a2f98038a0dd1d831d8/run46857952203/artifact15593105574;
[provenance](hosted-intel-preflight/artifact-provenance.json) binds the digest and
Darwin24.6.0/x86_64 report. That source excludes this peer port and has zero native
client invocations. No second preflight or other dispatch was requested.

Separate Codex writer observation remains unresolved: a controlled Python child's
Darwin flock blocks the observer, but F_GETLK returns PID -1 while reporting a
write lock. [Observed scalars](darwin-flock-observation.json) and Apple's
[implementation](https://raw.githubusercontent.com/apple-oss-distributions/xnu/main/bsd/kern/kern_lockf.c)
confirm this cannot be used as a positive PID attribution. No guard was weakened.
Manager permits the minimum equivalent native status/owned PID+SID observations;
that is separate port work, not a requirement to reproduce Linux procfs.

Actual five-client Mac behavior remains unproved. No capability/OS guard, native
pin or writer/lifecycle/history behavior is changed here. Preserve all prior Linux
proof and incomplete artifact-transfer facts; TASK-016 release remains held.
