"""Repository-only watcher CLI with a synthetic recording adapter, never inference."""

import argparse
import json
import os
from pathlib import Path

from fake_harness import FakeHarness
from worker_program import native_from_capture

from git_harness.cli import main
from git_harness.delivery import DeliveryResult, DeliveryStatus
from git_harness.harnesses import HARNESSES
from git_harness.harnesses.base import (
    Activity,
    Capability,
    DiscoverResult,
    ProbeResult,
    Unsupported,
)


class RecordingHarness(FakeHarness):
    def __init__(self, capture, control, native):
        super().__init__()
        self.capture, self.control, self.native = capture, control, native

    def discover(self, request):
        return DiscoverResult(self.native, ("caller frozen Native",))

    def state(self):
        return json.loads(self.control.read_text())

    def probe(self, request):
        state = self.state()
        if state.get("unsupported"):
            return Unsupported(Capability.PROBE, "synthetic unsupported probe")
        return ProbeResult(
            state.get("available", True),
            Activity(state.get("status", "idle")),
            "synthetic availability",
            safe_queue=state.get("safe_queue", False),
        )

    def send(self, request):
        state = self.state()
        record = {"message": json.loads(request.message), "pid": os.getpid()}
        descriptor = os.open(self.capture, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(descriptor, (json.dumps(record, ensure_ascii=False) + "\n").encode())
        finally:
            os.close(descriptor)
        return DeliveryResult(
            DeliveryStatus(state.get("delivery", "accepted")), "synthetic admission", "fake"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--control", type=Path, required=True)
    parser.add_argument("--native-capture", required=True)
    args, command = parser.parse_known_args()
    HARNESSES["fake"] = RecordingHarness(
        args.capture, args.control, native_from_capture(json.loads(args.native_capture))
    )
    raise SystemExit(main(command))
