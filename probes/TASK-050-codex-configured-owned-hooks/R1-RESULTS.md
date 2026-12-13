# TASK050 R1 narrow unit correction

Only works/tests/unit/test_codex_configuration.py changed from original09c835 candidate: timeout inventory loop uses hook_event, preserving parameter event. Payload/selected command/event assertions,15/3time limits, no stdout/no target assertions stay unchanged. Patch is R1.patch.

Existing configuration unit home11passed0failed0.75s; Ruff/format one file pass. New canonical440 `7fffca18291eefd278b3120b57696e39e1cc2af45d24d7e187062305c5135fcc`. Source/index/commit/CI/pub/owner holds remain. No new Native/full/build repeated.

Original source09c835/202focused/Native1P34.58s/23-file safe hash packet is byte-identical. R1 qualifies the earlier configuration-event coverage: before correction both parameterizations hit End; current11-unit result exercises Start and End independently. All product112/Native executed source bytes are unchanged. This unit file was not executed by the retained Native test; actual guarded Start0+End0 and saved-source branch proof remain applicable with that qualification. Reviewer narrow recheck requested; task stays WORK, no formal acceptance.
