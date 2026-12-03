# Pi canonical spelling of its newly created endpoint directory

Manager-authorized minimum TASK-028 correction: one existing expression now uses
`realpathSync(mkdtempSync("/tmp/gh-pi-"))` before existing chmod/scope/listen/
advertisement/cleanup. realpathSync was already imported. The creation prefix is
literal /tmp/gh-pi-, NOT os.tmpdir(); the initial actual-assessment wording was
editorially corrected, preserving its original Git history.

This canonicalizes the SAME newly created owned directory, not a different target
or arbitrary input. Directory0700/socket0600, exact advertised path, peer UID/PID,
inode/ownership/cleanup guards, original lifecycle and all budgets remain
unchanged. Core path validator and every other product/test/runner/workflow byte
are unchanged. No fallback spelling, relaxed path acceptance, new dependency,
interface, query framework or Native-client invocation.

Actual run47048219943 remains1FAIL57.89s/register endpoint canonicality, not a
registration/delivery/SDK acceptance. Raw hosted endpoint spelling was not
exported. The ordinary-process counterexample is source-supported and does not
establish the historical hosted alias spelling or a complete physical-cause
verdict. Original reviewer76b0e1e6 independently verified sameproof and ordinary
counterexample. Agy902/OC11878 and earlier Pi failures remain retained.

## Evidence and reproduction

Run from works/:

```sh
uv run --locked python ../probes/TASK-028/check_pi_endpoint_spelling.py
NODE_NO_WARNINGS=1 node --test ../probes/TASK-028/test_pi_endpoint_directory.mjs
uv run --locked python ../probes/TASK-028/check_pi_endpoint_directory_scope.py
uv run --locked pytest --no-cov -q tests/unit/test_pi* tests/unit/test_provisioning.py tests/unit/test_ci_release.py tests/unit/test_native_isolation.py tests/unit/test_codex_api.py::test_kernel_peer_identity_is_the_actual_python_server_child
```

- [Actual Core/ordinary Node counterexample](pi-endpoint-spelling.json): local
  Node26.12.1/Darwin filesystem creates the exact original /tmp prefix. Original
  spelling is noncanonical and actual Core.path rejects; realpath spelling of
  same inode passes. Directory0700 and normal cleanup retained. Relative Core
  path and missing actual endpoint still refuse. No raw path/PID exported.
- [Seven Node controls](pi-endpoint-directory-js.log):7PASS0fail/skip132.42ms.
  Actual creation/scope/listen/close source extracted after TS erasure executes
  against real Node filesystem/Unix sockets, without SDK/client. Canonical and
  controlled symlink roots create SAMEinode, advertise canonical socket, retain
  directory0700/socket0600 and close/remove the owned directory. Default literal
  prefix works. Missing created path refuses before chmod/advertisement. Create/
  realpath failures propagate original errors without fallback. Original close
  still refuses a changed socket inode and leaves it intact. Every fixture cleans
  its own resources normally. Runtime-warnings suppression is probe-only to keep
  public logs free of diagnostic PID prefixes; no product behavior change.
- [Focused existing suite](pi-endpoint-directory-suite.log):637PASS9.16s.
- [Exact scope](pi-endpoint-directory-scope.json): restoring only the one
  expression restores ENTIRE extension byte-for-byte to reviewedcc487950; all
  other product/tests/runner/workflow bytes identical. No lintable Python source
  change. Original accepted Darwin environment reader remains untouched.
- [Private uv build](pi-endpoint-directory-build.json):fresh0700 output;
  wheel/sdist extension.ts both byte-match source, archives/log0600. Shared old
  dist untouched; no executor full distribution-suite claim.

Initial Node probe extraction failed its anchor assertion before executing
controls because TS erasure retains annotation whitespace. Corrected the probe
anchor; [safe failure metadata](pi-endpoint-directory-initial-control.json)
retains private0600 raw provenance. Final7PASS supersedes that source-control
construction failure only; no earlier Native result is reclassified.

Original reviewer coherent exactsource review precedes manager-selected actual
validation. No local Native/client/newrun/retry/push/dispatch. TASK028WORK/
PiCodexClaude+allfivecyclepending/TASK016held/LICENSE preserved.
