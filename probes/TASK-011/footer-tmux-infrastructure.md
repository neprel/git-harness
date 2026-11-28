# TASK-011 disposable tmux test infrastructure

Manager authorized the minimum disposable derivative of accepted image51 for one
footer/known-unsubmitted-draft observation. No product/runtime Python/native pin
change or host tmux use. Infrastructure now passes, with **zero native harness
invocations**. Exact hashes/images/packages: footer-tmux-infrastructure-verification.json.

## Provisioning

Connected provisioning uses official signed Debian bookworm repositories and
explicit authenticated APT options (no insecure repositories/unauthenticated
packages). Source config, signed InRelease hashes, APT metadata, download URIs,
exact package versions/deb SHA256 and all command results are retained under
footer-tmux-provision-second/. Added only tmux3.3a-3, libevent-core-2.1-7
2.1.12-stable-8+deb12u1 and libutempter0 1.2.1-3, allarm64. No existing package
upgrade. Node/Codex/OpenCode/manifest/ps hashes before and after match.

Base51 -> provisioning intermediate438558cf -> fresh final885ac25f. Both stages
record full image IDs, architecture, no host mounts and removal. Network was
connected only for public system-package provisioning, then detached before
commit. Scratch /evidence and installer/cache paths were removed in a separate
network-none, native0 finalization; immutable provisioning report/debs retained
under /opt/task011-tmux for reproducibility. Metadata/file cleanup used ordinary
provisioning capabilities to remove APT-owned directories; this did not execute
tmux/native. Actual smoke returns to capdropALL+SYS_PTRACE/no-new-privileges,
networknone/no mounts and the existing strict foundation.

Preserved failures: first provision rejected a commented snapshot URL before any
APT command; exact first inner source is retained. Corrected parser checks active
source lines. First finalization had a generated Python string syntax error;
second capdrop cleanup could not remove an APT-owned0700 directory; both failed
containers removed and sources/evidence retained. Third provisioning-only cleanup
passes. No package download/install was repeated for those cleanup corrections.

## Isolated bootstrap smoke

footer-tmux-bootstrap-second/ passes on final885 image. Exact source341/archive
and foundation60a77 are frozen; real IPv4/IPv6/DNS denials and positive grandchild
trace precede audited tmux. Private socket, /dev/null config, fresh HOME and UTF8
locale prevent user tmux/config access. tmux3.3a starts a literal fake Python TUI,
records its exact executable, captures screen, sends unsent Unicode to that fake,
observes fake exit0, then kills only its own server and verifies exit by pidfd.
No Codex/OpenCode/model/provider executed. Raw commands, captures, trace, stdout/
stderr and exit0/container removal retained. Initial generator root-relative Git
pathspec failure and missing-capsule driver failure happened before any container;
recorded separately. The corrected generator uses explicit root Git -C.

This proves only infrastructure and invocation/capture/shutdown mechanics, not
native composer safety or public tmux delivery. Original reviewer must preflight
the exact next native fixture and image before the ONE authorized observation.

## Reproduction from works/

- uv run --locked python ../probes/TASK-011/provision-footer-tmux.py NEW_PROVISION_DIR
- uv run --locked python ../probes/TASK-011/finalize-footer-tmux.py NEW_FINALIZE_DIR
  (the retained driver reads the exact successful provisioning-second image).
- uv run --locked python ../probes/TASK-011/generate-footer-tmux-smoke.py
- uv run --locked python ../probes/TASK-011/run-native-probe.py footer-tmux-bootstrap.py NEW_SMOKE_DIR --image sha256:885ac25fdcf723ac100e9e50c48ecec2a97328e4995689be280490f96ef109b6

Preserve existing evidence directories. Rebuilding later requires the recorded
exact official package versions/artifact hashes; do not silently resolve a new
version. tmux invocation semantics checked against the official3.3a manual:
https://raw.githubusercontent.com/tmux/tmux/3.3a/tmux.1 (private -S socket, -f
config, UTF8 -u, direct new-session argv, capture-pane, send-keys, kill-server).

Replay hardening: successful installed inner script354f3da4 is preserved exactly
as provision-footer-tmux-inner-second-exact.py. The current inner replay script
now pins all three observed package versions and verifies their exact observed
SHA256 values; it is compiled, not re-executed. It refuses changed candidates or
artifacts rather than silently publishing a new dependency snapshot. Original
executed scripts/reports/image provenance remain unchanged.
