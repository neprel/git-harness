"""Private observed default-model composer; no model override or product use."""

from functools import partial

from draft_oracle import inspect_composer as inspect
from terms_probe import composer_candidate as candidate

composer_candidate = partial(candidate, expected_header="Gemini 3.1 Pro · low")


def inspect_composer(frame, cursor, output, expected):
    return inspect(frame, cursor, output, expected, candidate=composer_candidate)
