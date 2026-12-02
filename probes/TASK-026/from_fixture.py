"""Actual --from composition via the existing finite local two-turn provider.

Reuse foreground_fixture's HTTP/envelope scaffolding and retained upstream MIT
notice. Only the owned fixture's validation/diagnostic callbacks are replaced.
"""

import json
from contextlib import contextmanager

import foreground_fixture as base
from semantic_fixture import validate_seed

KEY, SELECTOR, LABEL, SEED = base.KEY, base.SELECTOR, base.LABEL, base.SEED
REPLY, SECOND, SECOND_REPLY = base.REPLY, base.SECOND, base.SECOND_REPLY
SENDER = "/tmp/task026-context/work/.sessions/chosen.json"
WIRE = json.dumps({"from": SENDER, "message": SECOND}, ensure_ascii=False)


def validate(value, turn=0):
    if turn == 0:
        return validate_seed(value)
    if turn != 1 or not isinstance(value, dict):
        raise ValueError("bounded sender turn required")
    contents = value.get("contents")
    if not isinstance(contents, list) or not 3 <= len(contents) <= 16:
        raise ValueError("registered context required")
    if any(base.marker_count(contents, marker) != 1 for marker in (SEED, REPLY, WIRE)):
        raise ValueError("original context and exact sender envelope required")
    final = contents[-1]
    if not isinstance(final, dict) or final.get("role") != "user":
        raise ValueError("final sender envelope must be user input")
    if base.marker_count(final, WIRE) != 1:
        raise ValueError("unique final sender envelope required")
    # Validate the actual literal substring, independent of product construction.
    parts = final.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 64:
        raise ValueError("bounded user text parts required")
    matches = [
        p["text"]
        for p in parts
        if isinstance(p, dict) and isinstance(p.get("text"), str) and WIRE in p["text"]
    ]
    if len(matches) != 1:
        raise ValueError("one complete envelope text part required")
    actual = matches[0][matches[0].index(WIRE) :][: len(WIRE)]
    if json.loads(actual) != {"from": SENDER, "message": SECOND}:
        raise ValueError("sender or Unicode multiline message changed")


@contextmanager
def fixture():
    previous_validate, previous_classify = base.validate_seed, base.classify

    def classify(value):
        result = previous_classify(value)
        result["exact_sender_envelope_occurrences"] = base.marker_count(value, WIRE)
        return result

    base.validate_seed, base.classify = validate, classify
    try:
        with base.fixture() as server:
            yield server
    finally:
        base.validate_seed, base.classify = previous_validate, previous_classify
