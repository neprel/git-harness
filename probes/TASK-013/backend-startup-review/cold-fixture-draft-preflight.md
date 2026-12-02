# Cold native fixture draft source check

Reviewer/1; preliminary source check before freezing the final capsule. No native
execution. Controller SHA256: bb25c5ead4f40b88c9a9d76e56efa572471d9affce038ce5a7b11f51e19d8023.

One concrete setup correction is needed: native-controller.py reads
XDG_CONFIG_HOME/opencode/service.json unconditionally for the receiving-profile
mismatch case. Fresh Workspace creates roots, Git Harness configure installs its
managed CLI/plugin config, and native ServiceConfig.read returns empty defaults
when this optional service config is absent; none guarantees this file exists.
The generator's provider bootstrap writes opencode.json, not service.json. Thus
config_before=config_file.read_bytes can fail before the intended mismatch check.
Preserve the optional file's prior absence or bytes, create the owned fixture
overlay for this case, then restore the same state. Do not require production
changes or add native invocations to fix this fixture setup.

This draft check does not approve a mutable capsule or replace final exact source/
wheel/controller/child preflight. Constructor631e098 source/portable checks pass;
R1/R2 remain closed. Native resource clear, no product edits.
