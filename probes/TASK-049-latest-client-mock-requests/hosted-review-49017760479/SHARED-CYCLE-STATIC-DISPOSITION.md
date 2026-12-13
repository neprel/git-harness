# Shared-cycle consumer compatibility: independent static disposition

Reviewer/1; exact source38064e60085e2591973be25a72e6bf1a14b91094, CIhead05fe8b7210baa4a8f631549b88bd2e391c1268a1, canonical440 d165cf98606af7d6b67a23ac1c0415718804c06c3cd0d1600f7590dde5fb4c50. Manager requested static disposition only. No implementation approval or hang-cause finding.

## Confirmed consumer gaps

cycle_protocol.py State.admit recognizes Claude TITLE only by exact legacy title_template with USERS[phase] and returns plain Cycle fixture. It neither accepts the exact TASK049-observed tools-used-before-summary prefix nor honors the known TITLE-only output_config.format JSON schema. Ordinary claude/capsule.py now accepts the precise legacy/new TITLE forms and implements the exact schema response, including strict additionalProperties is False. Cycle is a separate consumer of that same title operation and has not adopted those changes. Its phase1 USERS text already has no newline, so payload flattening is currently a no-op there; arbitrary whitespace normalization is unwarranted.

cycle_provider.py CycleHandler.gemini compares the auxiliary path only to gemini.AUX + ?alt=sse, the legacy preview alias. The corrected ordinary Antigravity fixture uses gemini.auxiliary_route(path), whose existing bounded ASCII model-component template excludes the selected primary stream route. Therefore the same observed non-preview auxiliary operation would still be refused in the cycle consumer before State.admit_gemini_title validates it. Existing cycle proof is847 bytes plus the unchanged AUX_SHA and phase4/aux1 ceiling, not model alias identity.

These are concrete static compatibility gaps relative to already observed TASK049 operations. They do not prove either operation occurred in the hosted stalled cycle, and do not explain the six-hour stall or Linux OpenCode incomplete result.

## Small bounded correction disposition

Reuse the existing Antigravity auxiliary_route helper at the cycle routing boundary. Preserve selected-primary routing, authority/framing/body bounds, exact847/AUX_SHA, phase4 identity, one cycle auxiliary request, existing context oracle, and unknown-operation refusal. Do not copy ordinary aux2 into cycle: the cycle has its own aux1 contract.

For Claude TITLE, reuse the already accepted exact prefix/schema response semantics while substituting only the cycle's own fixed USERS[phase] payload and fixed title label. Preserve model/protocol, exactly one user/one text block and complete old title-template bytes. Keep legacy plain response for absent format; only the exact known schema gets a fixed JSON title string through the existing Messages Step.text/SSE envelope; unknown schema including numeric0/0.0 for additionalProperties refuses before budget mutation. Do not reuse ordinary classify wholesale: its PAYLOAD, Main prefixes and ordinary one-turn rules are unrelated to the cycle's imported canonical context. Existing title_reply can inform or support a small shared exact-operation helper, but no general schema renderer or request classifier is warranted.

Canonical cycle receiving Main remains byte/order/role exact through controlled(messages)==expected(phase), one Main per receiving phase, no initial-source inference, current SID/Codex identity checks, unrelated-profile and duplicate guards. Preserve all phase transitions, aux1 per eligible phase, aggregate max_requests9 and five Main/four optional titles. Do not add retries, deadlines, broad request admission or raise quotas.

After manager authorizes exact source edits, meaningful existing test_cycle_protocol.py controls should cover legacy/new Claude TITLE and exact JSON response, malformed prefix/instruction/payload/extra messages or blocks, unknown/numeric-false schemas, duplicate TITLE, Main isolation; and cycle HTTP routing through the reused Gemini helper with unchanged wrong-length/hash/query/primary/phase/ceiling rejection. Focused unit controls and actual cycle evidence remain separate. No tests or Native execution performed by reviewer for this disposition.

## Existing Codex actual proof

Both completed actual Codex functional reports contain exactly six strict Boolean keys and all are true: source_absent, fresh_sid, new_owner, same_registration, no_inference, warning_recorded. Linux1P30.76s and macOS1P85.26s; Codex0.177.3 / Node22.19.0, per-OS architecture/binary/archive/lock hashes retained in partial-native-verification.json. This proves the approved absent-source branch on both OS; it does not qualify the incomplete shared cycles or full hosted run.

Source, index and owner state unchanged. Root LICENSE and original evidence preserved. Developer owns the single manager-authorized private cycle diagnosis; reviewer did not start another reproduction. Outbound native tool remains unavailable to reviewer; manager may read this persisted disposition.

## Developer proposal review

Read ../hang-diagnosis/CYCLE-PROPOSAL.md after developer's single faithful cycle run1P48.91s. Proposed three-file scope cycle_protocol.py, cycle_provider.py and existing test_cycle_protocol.py matches this disposition: exact known Claude TITLE forms/schema/fixed cycle reply, reused Gemini route classifier, unchanged Main/canonical/phase/hash/aux1/total9 guards. Independent static disposition supports that bounded compatibility proposal; manager implementation authorization and exact changed-source review remain required. Developer reports aux0 in every phase, so its successful actual cycle does not exercise either optional auxiliary compatibility branch. No hosted hang explanation or hosted gate replacement is established.
