"""Existing public CLI grammar for the next meaningful native gate, not a transport."""


def argv(python, target, text):
    return [
        str(python),
        "-I",
        "-B",
        "-m",
        "git_harness",
        "message",
        text,
        "--target",
        str(target.path),
        "--timeout",
        "2s",
    ]
