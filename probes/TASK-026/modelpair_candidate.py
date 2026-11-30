"""Fresh candidate appended to an actual initialized inactive Native index."""

import hashlib
import os
from dataclasses import asdict
from uuid import uuid4

from resume_fixture import REPLY, SEED

from git_harness.harnesses.antigravity.history import decode, serialize_candidate
from git_harness.harnesses.antigravity.selection import publish_inactive
from git_harness.history import (
    EventKind,
    MessageContent,
    PortableEvent,
    Provenance,
    Role,
    canonical_event_id,
    encode_event,
)


def exclusive(path, data):
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def install(root, output, guard, timeout, receiver_model, sid=None, trajectory=None):
    sid, trajectory = sid or str(uuid4()), trajectory or str(uuid4())
    events = []
    for index, (role, text) in enumerate(((Role.USER, SEED), (Role.ASSISTANT, REPLY))):
        provenance = Provenance("codex", "task026-import-source", index)
        events.append(
            PortableEvent(
                canonical_event_id(provenance),
                provenance,
                EventKind.MESSAGE,
                MessageContent(text),
                role,
            )
        )
    raw, losses = serialize_candidate(
        tuple(events),
        sid,
        trajectory,
        root / "work",
        "2026-11-30T00:00:00Z",
        receiver_model=receiver_model,
    )
    assert not losses
    canonical = b"".join(encode_event(event) for event in events)
    path = root / "home/.gemini/antigravity-cli/conversations" / (sid + ".db")
    profile = path.parent.parent
    selection = publish_inactive(
        profile, raw, sid, trajectory, root / "work", "2026-11-30T00:00:00Z", timeout, guard
    )
    for name in ("conversation_summaries.db", "jetbox_summaries_proto.pb"):
        exclusive(output / ("candidate-" + name), (profile / name).read_bytes())
    # This retained DB is OUR fixed synthetic constructor output, not a native
    # runtime database/body export. Native never opens or changes this copy.
    exclusive(output / "candidate.db", raw)
    exclusive(output / "candidate.jsonl", canonical)
    readback = decode(raw, sid)
    return {
        "native_id": sid,
        "trajectory_id": trajectory,
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_prefix_sha256": hashlib.sha256(canonical).hexdigest(),
        "cursor": asdict(readback.cursor),
        "candidate_created_exclusively": True,
        "publication": selection,
        "native_admission_verified": False,
    }
