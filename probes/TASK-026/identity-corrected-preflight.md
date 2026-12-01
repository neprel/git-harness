# Exact private identity PTY writer correction — developer/1

Original387e6714 failure remains immutable: Native ran one pair but no command
paste reached PTY, because base Claude View.write rejects bracketed /fork before
os.write. Product9b52b349/c278 unchanged. Correct identity_oracle now writes only
its allowlisted /fork or /clear directly to the private owned PTY after original
PID/birth, exact emptycomposer, API-key/header, modal, paste, cursor and row guards.
Partial paste or Enter is an error without retry. Separate Enter still requires
exact command readback; already submitted state never repeats Enter. No peer
tmux, product fallback, input bypass or broad command facility is introduced.

Seven offline tests exercise actual os.pipe writes, exact paste/Enter bytes,
modal/unknown/cursor/originalbirth refusal, original actual baseView restriction
with zero bytes, and partial-write refusal. Prior fake-only test did not discover
that concrete plumbing defect; replacement uses real I/O. Host-only tests first
missed works/tests import path; fixed explicit private support path (Linux first
prep passed). Retain identity-corrected-preparation-before-host-path.json; final
same-loader/sharedinstalledchecker/focused388 tests. Final Native0prep manifest216d0151/540inputs/container
removed+absence, no binary copied. All current private Ruff checks pass.

The finite original identity-preflight.md objective and source-proven exact
commands stay unchanged. ONE fresh identity-corrected-native-result at45/60/85s
under9b39973a; MAIN<=1+known847Btitle, directordinaryNative/default3.1, fork changed
ID then clear empty ID, oldcheckunknown/sendrefusal/descriptorunchanged, normal
exit qualified without direct End/finalcheckpoint claim. No original rerun,
uncertain resend, product/capability/whole-task claim or additional permission gate.
