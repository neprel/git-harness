# macOS cycle source boundary

Reviewer/1, exact frozen source38064e60085e2591973be25a72e6bf1a14b91094 / CIhead05fe8b7210baa4a8f631549b88bd2e391c1268a1.

No narrower executed cycle phase is established. All five adapter reports are complete; workflow sequential order places the subsequent unfinished invocation in the shared cycle. No current cycle report, controller checkpoint, diagnostics payload or stack is retained in the uploaded artifact.

Source explains the visibility limit, not the stall cause: scripts/run_native.py invokes Processes.capture(confined) on Darwin and forwards stdout/stderr only after capture returns (lines526–541). tests/support/workspace.py Processes.capture uses TemporaryFile for both outputs, waits for the confined root, closes owned children, then reads snapshots (lines69 onward). Therefore a quiet outer CI log cannot distinguish cycle startup, controller work, child cleanup, pytest finalization or capture cleanup. This is not proof of a pipe-EOF hang: this outer Darwin capture uses files.

scripts/run_native.py writes the final report only after pytest.main returns; cycle diagnostics are projected into that report afterward. Its live incomplete-report facility is restricted to Linux OpenCode/Antigravity acceptance, not the Darwin shared cycle. cycle_controller.py exports controller/diagnostic evidence in cleanup, but that private temporary evidence is not uploaded independently by the existing workflow. Absence in the final artifact does not prove the private controller never reached a particular step.

No root cause, deadline change or product change proposed. No Native rerun or extra instrumentation executed by reviewer. Linux last demonstrated checkpoint and exact original reports are separately retained in linux-last-case-correction.json. Developer may relay these bounded facts through its available native channel; reviewer outbound native tool remains unavailable.
