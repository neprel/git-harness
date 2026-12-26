"""Synthetic file-backed native adapter. Core code never reads this test format."""

import copy
import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path

from git_harness.harnesses.base import (
    Activity,
    MissingHistory,
    ProbeResult,
    ReadHistoryResult,
    WriteHistoryResult,
)
from git_harness.history import (
    CompactionContent,
    LossCounter,
    MessageContent,
    NativeCursor,
    ProjectionBoundary,
    Provenance,
    ToolResultContent,
    canonical_event_id,
    event_from_record,
    event_record,
)
from git_harness.session import NativeSession, atomic_json
from tests.support.fake_harness import FakeHarness


class HistoryHarness(FakeHarness):
    """File-backed tuples let real owned launch children share synthetic history."""

    def __init__(self, name: str, root: Path, *, images=True, compaction=True):
        super().__init__()
        self.name, self.root = name, root / name
        self.root.mkdir(parents=True, exist_ok=True)
        self.images, self.compaction = images, compaction
        self.active, self.fail_reads = set(), set()
        self.writes, self.reads = [], []
        self.fail_readback = False
        self.corrupt_readback = False
        self.write_error = None
        self.capabilities = replace(
            self.capabilities, identity_environment=(f"{name.upper()}_SESSION",)
        )

    def path(self, session_id):
        return self.root / (hashlib.sha256(session_id.encode()).hexdigest() + ".json")

    def data(self, session_id):
        return json.loads(self.path(session_id).read_text())

    def save(self, session_id, value):
        atomic_json(self.path(session_id), value)

    def records(self, session_id, values):
        result = []
        for index, value in enumerate(values):
            if isinstance(value, str):
                result.append({"omitted": value})
            else:
                event = replace(
                    copy.deepcopy(value),
                    event_id=canonical_event_id(
                        Provenance(self.name, session_id, index, f"record-{index}")
                    ),
                    provenance=Provenance(self.name, session_id, index, f"record-{index}"),
                )
                result.append(event_record(event))
        return result

    def create(self, session_id, values=()):
        value = {
            "id": session_id,
            "records": self.records(session_id, values),
            "projection": None,
            "projected_digest": None,
        }
        self.save(session_id, value)
        return session_id

    def append(self, session_id, event):
        value = self.data(session_id)
        index = len(value["records"])
        native = replace(
            copy.deepcopy(event),
            event_id=canonical_event_id(
                Provenance(self.name, session_id, index, f"record-{index}")
            ),
            provenance=Provenance(self.name, session_id, index, f"record-{index}"),
        )
        value["records"].append(event_record(native))
        self.save(session_id, value)

    def digest(self, records):
        return hashlib.sha256(
            json.dumps(records, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()

    def probe(self, request):
        active = request.session.session_id in self.active
        return ProbeResult(
            active, Activity.IDLE if active else Activity.OFFLINE, "synthetic native state"
        )

    def read_history(self, request):
        session_id = request.session.session_id
        self.reads.append(request)
        if session_id in self.fail_reads:
            raise OSError("synthetic endpoint unavailable; sensitive marker")
        if not self.path(session_id).exists():
            return MissingHistory(request.session)
        value = self.data(session_id)
        records = value["records"]
        start = request.cursor.record_count if request.cursor else 0
        if request.cursor and (
            request.cursor.harness != self.name
            or request.cursor.session_id != session_id
            or request.cursor.format_version != "synthetic-v1"
            or start > len(records)
            or self.digest(records[:start]) != request.cursor.prefix_sha256
        ):
            raise ValueError("synthetic native prefix changed")
        events, losses = [], {}
        for record in records[start:]:
            if "omitted" in record:
                losses[record["omitted"]] = losses.get(record["omitted"], 0) + 1
            else:
                events.append(event_from_record(record))
        cursor = NativeCursor(
            self.name, session_id, "synthetic-v1", len(records), self.digest(records)
        )
        projection = (
            value["projection"] if value["projected_digest"] == cursor.prefix_sha256 else None
        )
        return ReadHistoryResult(
            request.session,
            tuple(events),
            cursor,
            tuple(LossCounter(key, count) for key, count in sorted(losses.items())),
            ProjectionBoundary(**projection) if projection else None,
        )

    def write_history(self, request):
        assert request.dry_run is False, "core dry-run must never call a native writer"
        if self.write_error is not None:
            raise self.write_error
        session_id = f"{self.name}-import-{len(tuple(self.root.glob('*.json'))) + 1}"
        assert not self.path(session_id).exists(), "synthetic writer must create a new session"
        events, losses = [], {}
        for original in request.events:
            event = copy.deepcopy(original)
            content = event.content
            if isinstance(content, CompactionContent) and not self.compaction:
                losses["unsupported_compaction"] = losses.get("unsupported_compaction", 0) + 1
                continue
            if (
                isinstance(content, (MessageContent, ToolResultContent))
                and content.images
                and not self.images
            ):
                losses["unsupported_image"] = losses.get("unsupported_image", 0) + len(
                    content.images
                )
                event = replace(event, content=replace(content, images=()))
            events.append(event)
        records = self.records(session_id, events)
        value = {
            "id": session_id,
            "records": records,
            "projection": asdict(request.projection),
            "projected_digest": self.digest(records),
        }
        self.save(session_id, value)
        self.writes.append(session_id)
        copied = tuple(event_from_record(row) for row in self.data(session_id)["records"])
        if self.fail_readback:
            self.fail_reads.add(session_id)
        if self.corrupt_readback and records:
            record = value["records"][0]
            if "text" in record["content"]:
                record["content"]["text"] = "corrupted after verified write"
                self.save(session_id, value)
        return WriteHistoryResult(
            NativeSession(self.name, session_id, request.launch_directory),
            request.projection,
            True,
            tuple(LossCounter(key, count) for key, count in sorted(losses.items())),
            copied,
        )
