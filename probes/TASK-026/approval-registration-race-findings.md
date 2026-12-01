# TASK-026 actual dialog recognized before registration observation

2b2832cf/4065ed22 actual Native67/birth1796102270.16 reached the genuine command
permission dialog after Main1/request41137B/hash321f6ba6d728b7ba11710fe89f4445d0f14b129fcd4e5ed24952740ab1ef7cd0.
Exact command/header/approve1/cancel4 oracle now recognized it. The private immediate
`provider.main == 1 and target.path.exists()` assertion then failed. Main1 is
retained, so selected registration did not exist at that observation. No API,
terminal or cancel key was sent; no approval-state disposition/completion claim.
This does not prove registration can never appear while approval is pending.

Retain approval-command-dialog-native-result unchanged. Full154121-byte audit
passed; forcedcleanup(-9), export0/remove0/absence4.906679s; container9a141b12 removed.

Replace only the premature immediate registration assertion with waiting under the
existing45s deadline while fresh exact dialog and original owner remain observed.
No public input before actual selected descriptor and registered original owner
are verified. Use registered_owner explicitly when constructing the NativeSession.
If pending, record only expected owner-bound view native-ID presence/known state/
target match, not arbitrary files or private data. No manufactured registration,
API session, fake callback or first-turn prompt is added. Twelve controls pass1.20s;
Ruff/format pass. Product08abfee7/wheel90836 unchanged. Fresh597-input preparation
and source-bound output precede a corrected registration-readiness case; actual
approval delivery/terminal refusal/cancellation/normal completion remain pending.
