"""Private controlled test composer readback; never product terminal attestation."""

from right_probe import composer_candidate, paste_active


def inspect_composer(frame, cursor, output, expected, *, candidate=None):
    rows = frame.splitlines()
    x, y = cursor
    literal = ("> " + expected).rstrip()
    facts = {
        "candidate": (candidate or composer_candidate)(frame),
        "paste_mode": paste_active(output),
        "cursor_x": x,
        "cursor_y": y,
        "cursor_row_exact": 0 <= y < len(rows) and rows[y].rstrip() == literal,
        "cursor_position_exact": x in ((0, 2 + len(expected)) if expected else (2,)),
        "exact_composer_rows": sum(row.rstrip() == literal for row in rows),
        "prefixed_rows": sum(row.startswith(">") for row in rows),
    }
    facts["verified"] = (
        facts["candidate"]
        and facts["paste_mode"]
        and facts["cursor_row_exact"]
        and facts["cursor_position_exact"]
        and facts["exact_composer_rows"] == 1
    )
    return facts
