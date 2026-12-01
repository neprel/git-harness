"""One fixed normal model turn for SERVER-only/terminal-surface observation."""

from contextlib import contextmanager

import foreground_fixture as base
from semantic_fixture import validate_seed

KEY, SELECTOR, LABEL, SEED, REPLY = base.KEY, base.SELECTOR, base.LABEL, base.SEED, base.REPLY
SECOND = "TASK026_FALLBACK_SOURCE_NOSEND"
DRAFT = "TASK026_FALLBACK_DRAFT"


def validate(value, turn=0):
    if turn != 0:
        raise ValueError("source-only single response exhausted")
    return validate_seed(value)


@contextmanager
def fixture():
    previous = base.validate_seed
    base.validate_seed = validate
    try:
        with base.fixture() as server:
            yield server
    finally:
        base.validate_seed = previous
