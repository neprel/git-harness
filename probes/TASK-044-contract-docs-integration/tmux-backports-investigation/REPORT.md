# Existing Debian tmux prerequisite: concrete minimal proposal

Metadata/archive inspection only. No installation, image build, ordinary child
control, coding client, product/Dockerfile edit, shared-index use or hosted action.
The proposed patch is a separate review artifact, not an applied source change.

## Result

Official bookworm-backports arm64 tmux3.5a-2~bpo12+1 is a suitable correction
candidate because this actual Debian build does not use the affected utempter
path. It does NOT contain upstream fa5f3cef's two-line signal fix; do not claim
that a higher version implies that fix. The independent known-defect match and
historical native missing-reap window remain their original qualified evidence.

Evidence agrees at three independent build boundaries:

- Source configure.ac enables HAVE_UTEMPTER only with explicit --enable-utempter.
  Debian rules omit it and Build-Depends omits libutempter-dev. Both original
  affected calls remain conditional under HAVE_UTEMPTER. The two Debian patches
  touch compat.h/input.c, not this configuration or cleanup path.
- Package control/official signed Packages dependencies omit libutempter0.
- Extracted actual arm64 ELF has no libutempter NEEDED library and no utempter
  dynamic symbol. Static objdump inspection executes no tmux code. The ELF hash
  is39de92fa68e576958c7dcc12e29998dcf7792088e1c0245e32da9b9d23729bf9.

[Official package](https://packages.debian.org/bookworm-backports/tmux),
[official arm64 archive/hash](https://packages.debian.org/bookworm-backports/arm64/tmux/download),
[Debian patch series](https://sources.debian.org/patches/tmux/3.5a-2~bpo12%2B1/).
Local exact control/source/linkage: inspection.json, package-record.json,
package-control.txt, source/debian/, source/tmux-3.5a/, elf-private-headers.log and
elf-dynamic-symbols.log. Upstream archives and copyright notices are unchanged.

## Authenticity/integrity and current metadata

Downloaded official Debian HTTPS archives/indices. gpgv validates both official
archive signatures on current InRelease with the existing image's Debian archive
keyring, exit0; private temporary gpg home only, no owner key/config changes.
Release date2026-12-08, valid until2026-12-15. SHA256/size match Release→Packages.xz
and Sources.xz, Packages→binary deb, Sources→dsc/orig/Debian archives. The dsc
maintainer signature is not separately identity-verified; its exact bytes are
authenticated by signed archive Sources. See integrity.json and InRelease-gpgv.log.

tmux deb450768 bytes SHA256
bdbb9fc634fadd7b9dde2366826033e09d03381a578e3b47d4fd9a18a327e80c.
Package/source are same3.5a-2~bpo12+1. Metadata/archives in upstream/sources.json
retain exact URLs, lengths and hashes. No old harness acquisition/client changes.

## Minimal Docker diff and dependency scope

proposed-docker.patch changes only the existing apt RUN in
works/tests/native/Dockerfile.foundation: add official bookworm-backports source,
select only tmux/bookworm-backports, keep existing other packages/no-recommends
and apt-list cleanup. It uses the unchanged pinned Python/uv base; no global
-t backports target, apt upgrade, base OS/libc upgrade, source build or build deps.
Diff SHA256439f287efb68169c37247df994a31539852b2e07f79fbcec4ce656663c1946e3.

One new runtime dependency must be disclosed before installation:
**Bookworm libjemalloc2 5.3.0-1**, arm64 deb216952 bytes, installed632KiB, SHA256
866eba7688ec5cbb98200a05540c4909df6320557371b634b5d394cd32b9f252.
It is a dependency of Debian's existing-tool build, not a product/Python or build
dependency. Its libc6/libgcc-s1/libstdc++6 closure already exists in the candidate
image at sufficient versions. Other tmux dependencies libevent/tinfo/systemd/libc
are also present. Current libc is2.36-9+deb12u13; package requires>=2.34, ELF's
maximum referenced libc symbol version is2.34. No inspected dependency requires
a libc/base upgrade. See base-metadata.json, dependency-closure-base.json and
jemalloc-control.txt. [Official runtime dependency](https://packages.debian.org/bookworm/libjemalloc2),
[archive/hash](https://packages.debian.org/bookworm/arm64/libjemalloc2/download).
This is metadata closure analysis, not an executed apt solver/install result.

On a fresh foundation, old libutempter need not be installed by tmux. A derived
controlled image may retain its already installed library; no removal is proposed
because the new tmux ELF does not reference it. No unrelated package cleanup.

## Next coordinated step and limits

Request manager disposition of this exact Docker diff and single new runtime
dependency before applying/installing anything. After coordination, use existing
isolated package acquisition boundary, record exact installed package/linkage and
unchanged source/wheel; first verify an ordinary private child gets explicit final
tmux0 under the SAME existing destination audit/confinement. Do not remove audit,
accept kernel/helper0 instead of tmux0, add deadlines, repeat native clients or
claim a later pass diagnoses the historical signal window. Native Claude/cycle
verification needs separate exact-artifact coordination after that ordinary check.

Inspection is arm64 on the recorded current image; no other-architecture binary
or native execution proof is claimed. Official package metadata lists other
architectures, but no extra matrix was run. All stopped metadata-copy containers
are removed. The first os-release copy retained a symlink and failed to read;
setup1 preserves that zero-execution metadata attempt, corrected with a regular
source/-L copy. No source/index/owner state changes; root LICENSE preserved.
