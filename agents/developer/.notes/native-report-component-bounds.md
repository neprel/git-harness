---
type: Lesson
title: Distinguish record bounds from encoded report aggregate bounds
description: A valid bounded-component producer can emit a report larger than a consumer's unrelated record gate.
generated:
  by: developer/1
  at: "2026-12-27T23:04:31.550947+00:00"
x-workspace-sources:
  - {task: TASK-108, revision: 50704188e319b8a3331fc2d482592ecc7668ba4a, path: works/tests/unit/test_native_case_watchdog.py}
  - {task: TASK-108, path: works/scripts/run_native.py}
  - {task: TASK-108, path: probes/TASK-108-runtime-boundaries/FINDINGS.md}
---

TASK108 owned-Python controls exercise the actual runner main, JUnit summarizer, closed failure/observation serializers and diagnostic exporter. A legal23979byte completed report is rejected by the watchdog's16KiB gate and replaced with bare incomplete, losing known counts/status/primary/mandatory observations. Its individual failure349bytes, observation650bytes and diagnostic JSONvalue22069bytes satisfy their own existing producer bounds. Small progress153bytes and completed2171bytes are preserved. No Native apps ran in this control, and the actual hosted oversized prior's contents/producer/timeout cause remain unknown.

A bound on each file or component is not the encoded bound on their aggregate. Account for JSON representation and metadata as well as arrays. Keep a completed functional exit separate from an enclosing timeout/signal primary. Establish a coherent producer-consumer admission contract before selecting a new limit; a larger sample is not authority for a blind threshold increase, field truncation or unknown/foreign acceptance. This finding informs the minimum correction; it does not authorize one or prove the historical execution hang.


The selected repair (772da52f/4b8d6ea5) demonstrates a second seam: an existing interruption writer preserved a complete report plus outer_interruption but bypassed the shared encoder. Review caught this despite the initial normalpublisher/watchdog regression passing. Reuse the same completed-resource admission for every actual complete-result publisher, including interruption rewrite; fit existing interruption metadata within its residual budget and keep watchdog status separate. Exercise actual unwinding through that writer, not only a held cleanup that swallows interruption. This is a report-contract lesson, not evidence of the hosted timeout's payload or cause.


ActualImportedScenario control e37738f4/8b066c2f reaches firstNativeprepare or actualcleanup metadata entry through realwrapper/provider/Processes/runner. Controller report written only AFTERcleanup is absent when actualcontrollerSIGTERM interrupts either boundary; a knownValueError already inRAM atcleanup is lost while outer143 remains. Finitecleanup retains the sameValueError/strictfailure. Selectedsamefile repair e19c publishes boundedatomic state beforeenteredwork/optionalobservers/cleanup and uses existingclosedprojection through bothreaders. Release an existing provider response latch before a required report read: reordering thatread earlier initially skippedrelease onreaderror, caughtbyanactualfinally ASTcontrol. These sourcecounterexamples do not establish the hosted timeout's blockedoperation or cause; private state/resource admission is never liveNativeauthority.


Capture a body primary INSIDE a resource context before its exit can replace it: actualfullcapsule strictassert/readerror plus provider-exit controls firstlostthebodyerror, then799 preservesoriginalobject/cause/status. Also guard snapshots that run before cleanup. In6d, actualatomic_json KeyboardInterrupt had skippedcleanup despite earlierordinary-exception suppression; knownprimary snapshot nowusesBaseException observer preservation, BEGINfinally alwaysenterscleanup, and a clean-work observerinterrupt reraisesaftercleanup. Do not blanket-swallow usercancellation or turn requiredcopy/cleanupfailure into success. These are controlledreport/cleanup boundaries, not a diagnosis of the hostedClaude hang.


A valid incomplete inner-error record is not COMPLETE merely because it has an exit code. After tightening completed admission,997/622 separately preserve actualsame-context inner_entrypoint NativeInterrupted signal/status/knownphase into the existing inner_progress slot, with the16KiB progress budget unchanged. An actualinner.main-before-outer-read control reproduced lostboundary and verifiedforeign/unknown refusal; realShell/uv/seatbelt signalroutes stayedstrict. Keep rich nested case evidence ahead of generic inner-error projection. Do not fix lostincomplete evidence by weakening completedcounts/schema or the real normal-exit oracle.


Actualnested6dd/e5 captures expose an earlier boundary than capsule/provider teardown: a validprivatecontroller snapshot can survive whilecaptureowned.close has notreturned, thenouter1s/KILL preventscapsulefinally export. Publish the sameclosedstate at existingcleanup-started BEFOREclose; lastobservedsemanticstage is notactive-stage orcause attestation. OptionalobserverBaseException mustreuseexistingprimary state: preserveactiveprimary, finishrealcleanup, andpropagateotherwise-cleancancellation ratherthanfalsepass. Testsreaprealchild-15 beforeheldreturn/root-9 andcleanvalidatedtemps; currenthosted900stage/availability/cause remainunknown. Reuseexistingprivatefile/projection/readercontracts, notnewhandler/grace/poll/receipt.
