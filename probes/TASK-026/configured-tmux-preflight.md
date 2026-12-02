# Actual private tmux Native pane — bounded verification

Purpose: exercise unchanged installed b575e986 / wheel48cc current native API
against the actual ordinary TUI running in a test-owned tmux pane. The attached
tmux client PID is distinct from Native pane PID/birth; callback/Core checks use
Native PID. Private socket, pane env, executable and cwd are checked. All terminal
input is through the owned attached PTY; no peer panes, send-keys or paste-buffer.
The separate cat renderer remains output-only. Existing normal consent, initial
controlled turn, unsubmitted draft and exact before/after readback are unchanged.
No terminal fallback or actual process End claim. Fixture force-close is cleanup.

ONE Native TUI, TWO fixed mock Main replies/one known title, one native API send;
no automatic resend. Same Linux ARM image/network-none/deny+positive audit, no
mounts/ports/host Native/account/inference/publication. Existing 45/60/85-second
budgets and file bounds remain. Fresh configured-tmux-result only. Scope under
9b39973a; no redundant preflight approval gate. Original reviewer assesses actual
evidence before any support claim.

349 Linux preparation tests include a Python-only private tmux pane process and
cleanup check. Native binary absent, lint/import pass; preparation container
removed and absence verified. Earlier pre-import-sort preparation preserved.
