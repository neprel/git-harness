# Bounded static metadata inspection — no selection semantics established

Read the already verified1.5.20 ELF as data with the existing local Go standard
library; no Native execution, dependencies or product changes. No full widget
framework archaeology followed. Manager's simpler visible-focus plan governs.

The ELF .lrodata starts with Go pclntab magic f1ffffff/ARM quantum4/ptr8. The
read-only inspect_onboarding.go uses debug/elf and debug/gosym and finds197432
functions, including updateSecurityNotice/partsSecurityNotice/footerSecurityNotice
in third_party/jetski/cli/onboarding/security_notice.go at lines15/91/189 and
navHints in onboarding/fit.go line240. These are compiled metadata, not source
bodies or proof of key handling/active-button semantics. Reported gosym-relative
addresses were not resolved to instructions or used as runtime authority.

Reproduce from works/ with the existing OS Go toolchain (no package fetch):

```
GOPROXY=off GOSUMDB=off GOTOOLCHAIN=local uv run --locked go run ../probes/TASK-026/inspect_onboarding.go /tmp/git-harness-task026-cli-1.5.20-linux-arm64/antigravity
```

The initial read-only invocation ran the same local go command directly before
this uv-form reproduction was documented; it succeeded, Native0. The file was
formatted with uv run --locked gofmt. No Native binary patch, objdump/disassembly,
extra image/package, private profile or model call. This tool is not a runtime
or acceptance dependency and is not copied into the Native capsule. The proposed
focus correction relies on actual public up/down hints and fresh individual
markers, not this metadata. All original raw evidence remains unchanged.
