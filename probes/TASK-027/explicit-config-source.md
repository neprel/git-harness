# TASK-027 explicit native MCP selection: source confirmation

Developer/1, source only, 2026-11-30. Requested by original reviewer. No product
change, Claude invocation or permission/policy edit. Same pinned binary read in
UNSTARTED containers; reports confirm zero native invocations and removal.

| Pinned location | Normalized result | Report |
| --- | --- | --- |
| 224231250 onward | Startup filters dynamic entries through REe and ordinary entries through native policy; surviving dynamic entries merge after surviving ordinary entries | static-dynamic-final-merge.json |
| 237184000 onward | Interactive manager gets ordinary entries through pE; DTe filters the dynamic map, then surviving dynamic entries merge after ordinary entries | static-dynamic-final-merge.json |
| 216503813 | REe separates held entries, connect-time policy refusals and surviving configs | static-dynamic-policy-filter.json |
| 237191212 | DTe starts with REe and can further filter entries; this is not a policy bypass | static-dynamic-policy-filter.json |
| 216527568;224214107 | ZJr runs before onboarding. Valid enterprise-exclusive MCP config can refuse a non-exempt dynamic entry; malformed/unreadable enterprise config can drop it. Preparation returns on refusal, or updates its map and warns on drops | static-explicit-config-merge.json;static-explicit-reserved-selection.json |
| 216526350 | Native enterprise-config loader establishes presence; read/parse errors preserve exclusive control | static-dynamic-policy-filter.json |
| 216486626 | Osr handles reserved builtin names, not general dynamic-versus-project precedence | static-explicit-reserved-selection.json |

Non-strict exact explicit config can resolve same-name ambiguity for an entry
that native policy permits, without disabling unrelated servers. It cannot prove
unconditional selection or eligibility. Blindly adding it can change a working
fallback launch into native startup refusal under enterprise-exclusive config.
Resolve that case before automatic launch selection; do not launch a second
native process to disguise refusal. Unknown selection retains existing owned
argv/fallback. Original reviewer/manager coordinate the smallest bounded rule.
No native command is a passive lookup unless its source proves that it does not
connect or health-check servers.
