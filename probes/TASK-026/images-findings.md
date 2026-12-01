# Embedded image codec component — developer/1

Approved FEATURE005R3/CHANGE010R4. Current1.5.20 data-only descriptor proof in
image-codec-schema-proof.json (inspect_image_schema.py) confirms modern Media:
MIME1/inlinebytes2/blobref3 data-oneof0; URI5 is INDEPENDENT metadata, not that
oneof. LegacyImageData base64string1/MIME2/caption3/URI4. UserInput media9/images5,
PlannerResponse media20, GenericResult media4, MCP images5/media6 repeated fields.
Old image-schema-proof.json/0e0a helper are historical, unchanged.

Owning history.py only: preserve inline supported PNG/JPEG/GIF/WebP MIME/bytes/
array order in user/assistant messages and linked generic/MCP results; image-only
messages survive without inventing missing text. Writer emits modern inline Media
in existing native rows, preserving canonical input and existing publisher/receipt/
recovery. Legacy base64 normalizes CR/LF/canonical encoding with explicit counter.
Unknown image metadata, unsupported MIME and absent inline data are counted;
blobrefs/URIs are never fetched or flattened. Data2+blobref3 ambiguity/malformed
encoding refuses; data2+URI5 is valid and URI metadata omission counted. No new
runtime module/dependency/public Harness interface or model configuration.

Cursorv5 rejects v1-v4: v4 omitted images and cannot silently skip now-supported
content. No released-state migration is claimed. Stable event/row/block provenance
and complete-tool-pair prefix hold also protect planner images. Existing no-image
candidate bytes/events/losses exactly equal acceptedf94b809f for text2/linkederror4
(compare_image_projection.py/image-no-media-compatibility.json), Native0.

112 focused tests pass: independent pinned wire fixtures, image-only/legacy/
genericerror/MCP, unknown/private loss, oneof-vs-URI, bad data, exact MIME/bytes/
order/writer source preservation, completepair prefix and oldcursor refusal.
Actual Core import/readback/reuse test now covers images with exact canonical
prefix/no duplicated native publication. Ruff/format276 pass. FullMac/Linux/
package QA and original independent source review next. Current Native images
not verified: no runtime/public capability/full026 claim. An actual receiving
image-context/newturn oracle remains necessary. Tool/publicsavedorigin previous
acceptances remain scoped to their immutable old source/evidence.
