# TASK-028 Claude Darwin metadata source inventory — developer/1

The pinned Intel Claude2.1.295 artifact's embedded source text uses a Darwin
birth token and domain different from the existing Linux reader. This is static
source inventory and an ordinary OS control; no Claude process was started and
no product, gate, native fixture or workflow selector changed.

[Archive/member provenance and source-region hashes](claude-macos-metadata-source-facts.json)
bind the already integrity-verified npm archive and Mach-O member. Relevant
embedded functions obtain a known PID's birth token from `ps -o lstart= -p PID`,
force LC_ALL=C and TZ=UTC, trim stdout and use a1000ms subprocess bound. The
Darwin domain branch returns literal `darwin`. No new source snapshot is in Git;
the existing non-executable `.data` member remains private. Embedded source text
alone does not prove actual native session publication or compiled behavior.

[Ordinary Python child control](claude-darwin-start-observation.json) runs the
same system ps observation with C/UTC and a1s bound. Its parsed whole-second
UTC birth agrees with the child's truncated psutil birth; process birth remains
unchanged and the child exits zero. Repeat result is byte-identical; Ruff passes.
No raw PID, birth value or child environment is recorded in the public result.
Reproduce from `works/`:

```sh
uv run --locked python ../probes/TASK-028/check_claude_darwin_start.py
```

Current product gaps are concrete: metadata._process reads Linux procfs
stat/exe/cwd/namespace; metadata.observe rejects non-Linux; import_activity._writers
requires Linux namespace and decimal procStart; supervisor supports only Linux
ARM and its native pin. Existing exact home/session files, stable rereads,
version/kind/entrypoint/SID/status/cwd and owner/captured receipt checks must stay.
Native procStart is not an activation epoch, terminal attestation or old-hook
cleanup authority. This inventory proposes no broader identity framework.

Minimum next source scope would map the existing known-PID reader to the exact
Darwin native token/domain, retain existing lifetime/executable/cwd and stable
file observations, select the pinned Intel hash, and port the existing mapped
ordinary/import fixture OS controls. Actual native metadata publication and
lifecycles remain hosted acceptance obligations. Channels-specific Linux trace/
TTY controls need their own concrete OS mapping when that existing case is
prepared. No inferred Linux pidDomain or numeric Darwin token is acceptable.

Codex coherent source2bb4e1cd is with the original reviewer; its source and job
selection remain untouched. Pi2567ca8d/Agy90245489/OC11878ce1 accepted; TASK-028
WORK, Codex actual/Claude/shared cycle pending, TASK-016 held. No native client,
new session, run/retry, push, dispatch, archive or release.
