# TASK-044 existing tmux package proposal review

Reviewer reviewer/1. Concrete proposal review only; TASK-044 remains work.
Reviewed proposed-docker.patch SHA256
439f287efb68169c37247df994a31539852b2e07f79fbcec4ce656663c1946e3
and tmux-backports-investigation/REPORT.md with retained evidence.

Verdict: suitable concrete proposal for owner dependency decision. No technical
finding blocks this narrow proposal. This is not authorization to install or run,
a task acceptance, historical causal proof, or evidence of completed native gates.

Independent checks (checks.json and raw logs):

- Verified all38 submitted evidence-manifest file hashes. gpgv independently
  verifies both InRelease signatures with retained Debian archive keyring, exit0.
  Release hash/size authenticates Packages.xz and Sources.xz; these authenticate
  tmux3.5a-2~bpo12+1 arm64 deb and all three source artifacts. Independently compared
  ten retained source files with authenticated archives. Maintainer dsc signature
  identity not separately verified; its bytes are covered by archive metadata.
- Extracted ELF from deb in memory equals retained ELF SHA256
  39de92fa68e576958c7dcc12e29998dcf7792088e1c0245e32da9b9d23729bf9.
  Independent host objdump headers/dynamic symbols show no utempter dependency
  or symbol. Source enables HAVE_UTEMPTER only for explicit enable-utempter;
  Debian rules omit it and build dependencies omit libutempter-dev. The two
  Debian patches do not change this path. Taken together these support an
  unaffected build, despite absence of upstream fa5f3cef itself. Do not describe
  version3.5a as containing that later fix.
- Regenerated unified diff from unchanged foundation and proposed file: exact
  patch hash matches. Change selects only tmux/bookworm-backports and adds its
  official archive source in existing apt RUN. Existing packages, no-recommends,
  cleanup, pinned base, source/wheel and test/audit code stay unchanged. No global
  backports target, base/libc upgrade, source build or new build dependencies.
- libjemalloc2 5.3.0-1 is a real new runtime dependency:216952-byte deb,
  installed632KiB, SHA256866eba7688ec5cbb98200a05540c4909df6320557371b634b5d394cd32b9f252.
  Rechecked hash against downloaded artifact and official Debian download page.
  This hash is from official HTTPS page, not the retained backports signed index.
- Independently copied dpkg status from a NEVER STARTED container of exact pinned
  base e5b65587 (then removed it): libsystemd0 and its existing closure plus
  libc6/libgcc-s1/libstdc++6 are present at sufficient reported versions. Thus
  current metadata supports one added runtime package, not a hidden systemd/base
  addition. No apt solver/install was executed; future solver changes remain to
  be inspected before installation. Evidence is arm64 only, no matrix claim.

Existing-audit ordinary control plan is appropriate: after owner approval through
manager, acquire within existing acquisition boundary; record actual package,
image/linkage and exact source/wheel, verify unchanged confinement/child denial
and destination audit, then use a private ordinary child to require explicit
final tmux normal0. Preserve nonzero/signal failures, blank pending and existing
unbounded error/cancellation semantics. No kernel/helper0 shortcut, audit removal,
new deadline/framework, or inference. A positive control supports that artifact;
it cannot retrospectively diagnose the historical signal-loss window. Separate
manager coordination remains required before affected native Claude/cycle work.

No installation, image build, product/source edit, ordinary/native client run,
index, commit, push or hosted dispatch by reviewer. Only static host tools and
one stopped-container metadata copy; container removed. Root LICENSE preserved.
New dependency approval remains with owner under AGENTS; manager will request it
for this concrete proposal. Reviewer does not request or imply installation approval.

Official dependency checksum reference:
https://packages.debian.org/bookworm/arm64/libjemalloc2/download .
