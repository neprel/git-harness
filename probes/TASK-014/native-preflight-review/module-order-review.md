# Pi module-order correction: source component PASS

Reviewer/1 independently reviewed exactf54961ba786859c8b1bbb37e01eaeee22872ab8f.
The sole product change sorts module records by package-relative path string,
as required by the existing retained EXPECTED_MODULES aggregate. No pin, byte,
count, platform, interface or dependency change. Necessary correction accepted.

Independently parsed the retained native-initial.py table and compared all165
entries with native-module-order-static/report.json: exact match. Recomputed
string-order db6de2432c870d28a9c06d19a9fda92c5b06fd93230c1d6468f3d3367b311052
and Path-order fdb557cad7ba23266130e5269b15e2ac81fdff61bdb86545410c9d028170b889.
Static command evidence contains create/copy/remove only, no start or execution.
This explains the observed setup failure without waiving native pin integrity.

In a frozen exactf54961b snapshot, all24 test_pi_native checks pass; see
[module-order-focused.log](module-order-focused.log). Replacing only that private
snapshot's verifier with its pre-correction source makes the new nested-cli
regression fail at the expected module aggregate check; see
[module-order-before.log](module-order-before.log). Restored corrected source also
verifies the actual retained npm-source/dist/cli.js package using Python only.
No Node/Pi/SDK/model/native process or container executed by reviewer.

Component acceptance only. New exact wheel, required source/package evidence and
updated frozen preflight remain pending; original failed bundle is unchanged and
prior ONE authorization consumed. No task lifecycle move, capability acceptance
or clearance for another native execution. Reviewer product edits zero.
