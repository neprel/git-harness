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
