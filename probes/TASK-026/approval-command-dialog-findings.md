# TASK-026 actual permission dialog observed; private label mismatch retained

6d28a379/be519a3a actual Native66/birth1796102071.81, attached81: exact composer
seed/Enter, first actual3.1 request41137B/hash220cea7307477adcbaeed6a5cdf9cc4accc134bdd5e73a2d702c07e31b981aa0
accepted by strict actual-schema fixture; fixed run_command emitted. Native shows
`Requesting permission for:` and the exact synthetic command. Public controls:
`> 1. Yes, run command`, `4. No, cancel`; options2/3 persist approval (never chosen).
Old private oracle required default `Do you want to proceed?`/`Yes, proceed`, so
no key, API or terminal attempt occurred at this dialog. It stayed until45s
controller deadline/forced cleanup(-9). Native UI's `Ran (...)` text alone is not
execution evidence; marker guard did not observe a file. No approval bypass.

Preserve approval-declared-tool-native-result unchanged. Full2130301-byte audit
passed, export0/remove0/absence48.298493s; container42349148 removed. This proves
an actual permission dialog and schema-response path, not the remaining delivery,
terminal refusal, cancellation/completion or normal-exit criteria.

Accept only the additional exact observed command-form header/approve label,
with exact command, unique visible cancel/approve digits and source-verified numeric
selection. Reject mixed headers, ambiguous/missing cancel, always-deny/allow labels.
Default-form support remains exact. Never Enter/Escape or a default approval.
Twelve controls pass1.24s, Ruff/format pass. Public CLI disposition must match its
actual accepted/deferred/uncertain text and exit; invalid/setup errors do not pass.
Accepted API queue is permissible but needs its own bounded continuation proof.
Fresh597-input Native0 preparation and source-bound output precede one corrected
command-dialog case. Product08abfee7/wheel90836/capabilities remain unchanged.
