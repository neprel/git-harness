"""Test-only observation of exact installed probe returns; never alters results."""

import hashlib
import re
import sys
from pathlib import Path

from git_harness.harnesses.claude import observation
from git_harness.tmux import TmuxTransport


def _frame(text):
    raw = text.encode("utf-8")
    if len(raw) > 20000:
        raise ValueError("bounded fixture frame exceeded")
    return {"text": text, "sha256": hashlib.sha256(raw).hexdigest()}


def _event(stage, frame, result):
    values = frame.f_locals
    entry = {"stage": stage}
    if stage == "foreground":
        entry["returned"] = result if type(result) is bool else None
        before = values.get("before")
        if isinstance(before, tuple) and len(before) == 5 and all(type(x) is int for x in before):
            entry["kernel_tty"] = list(before)
    elif stage == "geometry":
        raw = values.get("raw")
        if raw is not None:
            if (
                not isinstance(raw, str)
                or len(raw) > 128
                or re.fullmatch(r"[-0-9\t\r\n]*", raw) is None
            ):
                raise ValueError("geometry is outside primitive whitelist")
            entry["raw"] = raw
        entry["returned"] = (
            list(result)
            if isinstance(result, tuple)
            and len(result) == 4
            and all(type(x) is int for x in result)
            else None
        )
    else:
        entry["returned_view"] = result is not None
        for key in ("before", "endpoint", "geometry", "after_geometry", "visible"):
            entry[key + "_present"] = values[key] is not None if key in values else None
        for key in ("first", "second"):
            if key in values:
                if not isinstance(values[key], str):
                    raise ValueError("frame is not text")
                entry[key] = _frame(values[key])
        if "first" in values and "second" in values:
            entry["frames_equal"] = values["first"] == values["second"]
        if "geometry" in values and "after_geometry" in values:
            entry["geometry_equal"] = values["geometry"] == values["after_geometry"]
        if "observed" in values and "after_native" in values:
            entry["native_observations_equal"] = values["observed"] == values["after_native"]
    return entry


def observe(call, record, package_root):
    """Return/raise the original call unchanged, even if this observer fails."""
    record.update(events=[], errors=[])
    expected = Path(package_root).resolve()
    targets = {
        TmuxTransport._foreground.__code__: ("foreground", expected / "tmux.py"),
        observation._geometry.__code__: ("geometry", expected / "harnesses/claude/observation.py"),
        observation.capture_visible.__code__: (
            "capture",
            expected / "harnesses/claude/observation.py",
        ),
    }
    valid = all(Path(code.co_filename).resolve() == path for code, (_, path) in targets.items())
    previous = sys.getprofile()
    if not valid:
        record["errors"].append("exact_module_path_mismatch")
    if previous is not None:
        record["errors"].append("existing_profile_untouched")

    def profile(frame, event, result):
        if event != "return" or frame.f_code not in targets:
            return
        try:
            if len(record["events"]) >= 16:
                if "event_limit" not in record["errors"]:
                    record["errors"].append("event_limit")
                return
            record["events"].append(_event(targets[frame.f_code][0], frame, result))
        except Exception as error:
            if len(record["errors"]) < 16:
                record["errors"].append(type(error).__name__)

    installed = False
    try:
        if valid and previous is None:
            try:
                sys.setprofile(profile)
                installed = True
            except Exception as error:
                record["errors"].append(type(error).__name__)
        return call()
    finally:
        if installed:
            try:
                sys.setprofile(previous)
            except Exception as error:
                record["errors"].append(type(error).__name__)
