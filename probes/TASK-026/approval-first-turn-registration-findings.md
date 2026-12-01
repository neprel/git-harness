# TASK-026 actual first-turn approval: deferred message and unsafe terminal refusal

Correction to the original e0992b79 report, identified independently by reviewer/1:
registration_pending/pending_view were EARLY observations, not final absence.
Full immutable approval-registered-dialog-native-result/terms.json records LATER
registration and the actual actions below. The old claim that no descriptor/API/
terminal/cancel appeared in45s was incorrect. Preserve all raw bytes and Git history.

Sourceb651856a/manifestab71c16a: actual owned Native, Main1 command dialog with exact
command and Yes1/No4. After initial registration wait, current probe availableTrue,
BUSY, safe_queueFalse/safe_terminalFalse. One installed public message returned
exit3/deferred (`session cannot safely accept input`). Actual dialog stayed intact.
Real shared TmuxTransport returned deferred, operations[], and dialog stayed intact.
Marker absent before both attempts. Explicit observed NoCancel4 was submitted.
No subsequent Main2/new Stop/completed fixed reply was observed before45s deadline;
private completion assertion failed and cleanup was forced(-9). Underlying initial
registration delay/cause is not established. It was not permanent absence.

Full2083863-byte audit passed; export0/remove0/actualabsence48.307514s;
containera1e86d92 removed. These are qualified actual delivery/refusal observations,
not a complete normal-exit case, queued inference or full TASK-026 acceptance.

The separate existing-conversation case was already prepared/executed in e0992b79
under the mistaken absence interpretation. It is retained as an additional valid
scenario, not a required workaround or new product discovery prerequisite. It
observed accepted API admission while the dialog stayed open and the same unsafe
terminal refusal; see approval-native-results.md. Product08abfee7/wheel90836 exact.
