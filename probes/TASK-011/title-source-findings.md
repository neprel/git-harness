# Pinned title source hypothesis, no native attribution

Source-only official openai/codex360319d8dee62d87e2d59fc0c21805d79519cfed.
Exact fetched blobs/SHA256/URLs in title-source/manifest.json; MIT notices kept.
TUI app/thread_title.rs62-110 starts a background request. Lines90-108 use
ThreadSource::Feature(thread_title), same provider/current model for a custom
provider; temporary_structured_request.rs142-157 marks that thread ephemeral.
Title prompt279-290 prefixes instructions and User prompt before bounded input;
turn195-203 sends that full text as a new user input with output_schema.
app/app_server_events.rs235 hides thread_title/system feature sessions from
normal UI routing; event_dispatch.rs3039 accepts automatic generated results
only if not cancelled, parsed and origin still has no saved name. Manual rename
cancels pending generation. No production disable switch is inferred here;
current fetched excerpts do not prove an automatic trigger/feature toggle.

This is a plausible source-supported auxiliary explanation for IDLE-containing
provider request2 without main reply1. It does NOT identify that actual request:
old raw input/schema/instructions/metadata were not exported. Diagnostic must
save complete bodies before any actual attribution or fixture classification.
No product/native/config changes or native execution resulted from source reads.
