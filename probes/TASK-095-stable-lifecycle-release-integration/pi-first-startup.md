# Pi first managed invocation: missing FILE parent

Original CI51447086884 / source d0151b1a, Linux artifact17709599782: Pi first managed view exited before registration; target absent, no helper diagnostic. Actual foreground exit code, stderr and cleanup cause are not retained publicly. Standalone Pi MCP passed separately. No wrapper/Node failure is inferred from those fields.

A deterministic TEST defect is in the fresh invocation. The capsule selects DIR `selected`; controller construction resolves its target to `work/selected/agent.json` without creating state. View A then invokes public run with that FILE path although its parent does not exist. Core `resolve_target(create=True)` requires an explicit FILE's parent to exist, so this argv fails before Native launch. The expected directory-target path permits normal creation of the configured state directory. Existing B resume has a real captured FILE and is unchanged.

The owning Python control extracts the actual View A argv from the controller and runs read-only public CLI planning with a synthetic adapter. With no registration parent, the prior argv is RED (exit2); the directory-target correction is GREEN (exit0), and planning still creates no state. This establishes a fixture precondition defect, not a retrieved hosted exit code or successful Native wrapper execution.

Correction7a25beb65ecdb09e97d96a1a20f69c2a51e51d2d changes only A's target to its captured launch directory and adds that regression. Full release-lifecycle/Pi-launch/Pi-native-owning modules144P (3.28s), Ruff2P. Product runtime/defaults, wrapper recipe, Node/package/profile checks, B resume, model/consent/history/exit oracles, workflow and package inputs are unchanged. No additional Native executed. Actual first wrapper launch, SDK-edit resume and bothOS qualification remain pending the normal route.

Coordination: reviewer1 owns live CI task writes. This separate material contribution does not overwrite its task/FINDINGS or imply completion of the still-running cohort.
