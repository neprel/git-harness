# Actual error consumer selects short_error2 — developer/1

After f50c08ad counterexample, bounded pinned-ELF source inspection establishes
why user1/model9 did not affect provider context. No Native execution or another
field-variant trial. `inspect_tool_error_consumer.go` verifies artifact SHA,
Go function identities/PC-source lines/code hashes and exact ARM64 words:

- GenericStringConverter.ToOutputString8bd1bc0 first calls
  defaultStatusOutputString8bd13a0 and returns its nonempty status output before
  reading Generic.result (8bd1be0/8bd1be4).
- defaultStatusOutputString compares status7 at8bd1598, loads Step.error at
  offset0x18 (8bd15a4), then stringoffset0x40 (8bd15b4).
- Pinned CortexErrorDetails.GetShortError7c89a00 reads that same offset0x40;
  current descriptor names field2 short_error. User1 and model9 have different
  offsets0x8/0x18. Proofs: tool-error-consumer-proof.json and
  tool-error-short-schema-proof.json.
- Status7 uses actual literal `Encountered error in step execution: %s`;
  Gemini functionResponseFromString9f6a6e0 selects key `error` for the tool-error
  flag. The existing isolated request confirms that flag/key and missing marker.

Minimal correction adds original ToolResult.text to short_error2 in the matching
column/envelope, retaining existing1/9, generic text, status7, IDs/arguments and
cursor projection. Wire regression now checks selected consumer field2.
93 focused tests pass. Fixed provider oracle is stricter: exact response
`{"error": "Encountered error in step execution: TASK026_TOOL_RESULT"}`;
no downgrade of is_error or acceptance of absent/modified output. Its diagnostics
retain error scalar only when equal to that known synthetic value or the exact
known empty-source prefix; other strings get type/size/hash only.9HTTP tests pass.

Reproduce from works: `go run ../probes/TASK-026/inspect_tool_error_consumer.go ELF`.
For short descriptor, call existing inspect_tool_error.inspect(ELF,
error_numbers=(1,2,9)); default output remains original1/9 proof-compatible.
FullQA/build/original source review precede one fresh corrected Native case.
Current source inference is established by consumer instructions; actual corrected
continuation/suffix/saved-origin resume remain unverified. All prior FAILs stay.
