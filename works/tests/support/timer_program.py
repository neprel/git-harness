"""Actual timer CLI with a file-backed synthetic adapter; no native/model access."""

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from git_harness.cli import main  # noqa: E402
from git_harness.delivery import DeliveryResult, DeliveryStatus  # noqa: E402
from git_harness.harnesses import HARNESSES  # noqa: E402
from git_harness.harnesses.base import (  # noqa: E402
    Activity,
    DiscoverResult,  # noqa: E402
    ProbeResult,
)
from tests.support.fake_harness import FakeHarness  # noqa: E402
from tests.support.worker_program import native_from_capture  # noqa: E402


class TimerHarness(FakeHarness):
    def __init__(self, native):
        super().__init__()
        self.native = native

    def discover(self, request):
        return DiscoverResult(self.native, ("caller frozen Native",))

    def probe(self, request):
        state = json.loads((Path(request.session.session_id) / "timer-state.json").read_text())
        if state.get("error"):
            raise OSError("synthetic endpoint unavailable")
        return ProbeResult(
            state.get("available", True),
            Activity(state.get("activity", "idle")),
            "synthetic timer endpoint",
            safe_queue=state.get("safe_queue", False),
        )

    def send(self, request):
        root = Path(request.session.session_id)
        state = json.loads((root / "timer-state.json").read_text())
        with (root / "timer-admissions.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(
                json.dumps(
                    {
                        "payload": json.loads(request.message),
                        "observed_at": datetime.now(UTC).isoformat(),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
        return DeliveryResult(DeliveryStatus(state.get("result", "accepted")), "synthetic", "fake")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--native-capture", required=True)
    args, command = parser.parse_known_args()
    HARNESSES["fake"] = TimerHarness(native_from_capture(json.loads(args.native_capture)))
    raise SystemExit(main(command))
