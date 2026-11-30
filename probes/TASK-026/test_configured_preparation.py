"""Finite alternate comes only from Native-advertised same-base model IDs; Native0."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from configured_initialize import alternate_model  # noqa: E402

from git_harness.harnesses.antigravity.wire import (  # noqa: E402
    bytes_field,
    integer_field,
    text_field,
)

A = "gemini-3.8-flash-low"
B = "gemini-3.8-flash-high"


def entry(name, number, disabled=False):
    return bytes_field(
        1,
        text_field(21, name)
        + bytes_field(2, integer_field(1, number))
        + integer_field(4, int(disabled)),
    )


def test_alternate_is_actual_advertised_distinct_same_mock_base_not_a_default():
    raw = entry(A, 111) + entry("unrelated-provider-model", 222) + entry(B, 777)
    assert alternate_model(raw, A) == {"id": B, "plan_model": 777}


@pytest.mark.parametrize(
    "raw",
    [
        entry(A, 111),
        entry(A, 111) + entry("unrelated-provider-model", 222),
        entry(A, 111) + entry(B, 777, True),
        entry(B, 777),
    ],
)
def test_missing_disabled_or_cross_provider_alternate_fails_without_a_launch(raw):
    with pytest.raises(ValueError):
        alternate_model(raw, A)


def test_failure_details_preserve_local_reason_and_locations_without_secret_or_locals():
    from configured_initialize import failure_details

    secret = "synthetic-short-secret"
    try:
        alternate_model(entry(A, 111), A)
    except ValueError as error:
        report = failure_details(error, {})
    assert report["error_reason"] == "no advertised alternate on the fixed Gemini mock base"
    assert report["error_locations"][-1]["function"] == "alternate_model"
    assert report["error_locations"][-1]["file"] == "configured_initialize.py"
    assert report["error_locations"][-1]["line"] > 0
    assert set(report["error_locations"][-1]) == {"file", "function", "line"}
    try:
        raise ValueError("local failure " + secret)
    except ValueError as error:
        report = failure_details(error, {"ANTIGRAVITY_CSRF_TOKEN": secret})
    assert secret not in str(report)
    assert len(report["error_reason"]) <= 256
    assert len(report["error_locations"]) <= 8


def test_setup_exception_retains_stage_reason_locations_and_always_closes(tmp_path, monkeypatch):
    import json
    import time
    from types import SimpleNamespace

    import configured_initialize as case

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "works"))
    from tests.native.claude import channel_controller

    class FailedView:
        pid = 123
        birth = 456.0
        status = None
        closed = False

        def __init__(self, *args):
            pass

        def pump(self):
            raise ValueError("fixture terminal preparation failed")

        def close(self):
            self.closed = True
            self.status = -9
            return True

    view = FailedView()
    monkeypatch.setattr(channel_controller, "View", lambda *args: view)
    monkeypatch.setattr(case, "ROOT", tmp_path)
    monkeypatch.setattr(case, "OUTPUT", tmp_path)
    monkeypatch.setattr(case, "process_alive", lambda _: False)
    with pytest.raises(RuntimeError, match="initialization did not complete"):
        case.initialize({}, None, A, time.monotonic() + 1, SimpleNamespace(main=0))
    saved = json.loads((tmp_path / "initialization.json").read_text())
    assert saved["stage"] == "normal_setup"
    assert saved["error_type"] == "ValueError"
    assert saved["error_reason"] == "fixture terminal preparation failed"
    assert saved["error_locations"][-1]["function"] == "pump"
    assert saved["initialized"] is False and saved["model_calls"] == 0
    assert saved["forced"] is True and view.closed and saved["exit"] == -9


@pytest.mark.parametrize("failure", ["endpoint", "catalog"])
def test_catalog_failure_identifies_stage_and_callsite_offline(tmp_path, monkeypatch, failure):
    import hashlib
    import time
    from types import SimpleNamespace

    import configured_initialize as case

    from git_harness.processes import ProcessIdentity

    executable = tmp_path / "synthetic-executable-data"
    executable.write_bytes(b"not an executable")
    monkeypatch.setattr(case.native, "PIN", hashlib.sha256(executable.read_bytes()).hexdigest())
    monkeypatch.setattr(case.native, "_same", lambda *args: True)

    def address(*args):
        if failure == "endpoint":
            raise ValueError("current native endpoint unavailable")
        return "localhost:12345"

    monkeypatch.setattr(case.native, "_address", address)
    monkeypatch.setattr(case.native, "_unary", lambda *args: (True, entry(B, 777)))
    process = SimpleNamespace(
        exe=lambda: str(executable),
        environ=lambda: {"HOME": str(tmp_path), "ANTIGRAVITY_CSRF_TOKEN": "fixture-only"},
        net_connections=lambda **kwargs: [
            SimpleNamespace(
                status=case.psutil.CONN_LISTEN,
                laddr=SimpleNamespace(ip="127.0.0.1", port=12345),
            )
        ],
    )
    report = {}
    with pytest.raises(ValueError) as caught:
        case.read_test_catalog(
            process,
            ProcessIdentity(123, 456.0),
            None,
            {"home": str(tmp_path), "model_id": A},
            time.monotonic() + 1,
            report,
        )
    report.update(case.failure_details(caught.value, {}))
    if failure == "endpoint":
        assert report["stage"] == "catalog_owned_endpoint"
        assert report["error_reason"] == "current native endpoint unavailable"
        assert report["error_locations"][-1]["function"] == "address"
    else:
        assert report["stage"] == "catalog_alternate_selection"
        assert report["error_reason"] == "current model is missing or ambiguous"
        assert report["error_locations"][-1]["function"] == "_catalog_config"


def test_catalog_facts_distinguish_missing_duplicate_and_safe_builtin_wire_shape():
    from configured_initialize import catalog_facts

    raw = entry(A, 111) + entry(A, 111) + entry(B, 777, True)
    raw += entry("private-endpoint-secret", 999)
    facts = catalog_facts(raw, A)
    assert facts["top_level_wire_counts"] == {"1:2": 4}
    assert facts["client_config_count"] == 4
    assert facts["selected_exact_match_count"] == 2
    assert facts["selected_builtin_id"] == A
    assert facts["builtin_model_facts"][2] == {
        "id": B,
        "label": None,
        "model": 777,
        "alias": None,
        "disabled": 1,
    }
    assert "private-endpoint-secret" not in str(facts)
    assert catalog_facts(entry(B, 777), A)["selected_exact_match_count"] == 0
    wrapped = bytes_field(7, bytes_field(1, entry(A, 111)))
    assert catalog_facts(wrapped, A)["top_level_wire_counts"] == {"7:2": 1}
    assert catalog_facts(wrapped, A)["client_config_count"] == 0


def test_alternate_excludes_canonical_current_model_when_status_id_is_its_label():
    label = "Gemini 3.8 Flash (Low)"
    raw = bytes_field(
        1, text_field(21, A) + text_field(1, label) + bytes_field(2, integer_field(1, 111))
    ) + entry(B, 777)
    assert alternate_model(raw, label) == {"id": B, "plan_model": 777}


def test_context_oracle_allows_native_runtime_wrappers_and_preserves_order_and_uniqueness():
    from resume_fixture import REPLY, SECOND, SECOND_REPLY, SEED, classify, validate_context

    def row(role, text):
        return {"role": role, "parts": [{"text": text}]}

    rows = [
        row("user", SEED),
        row("model", REPLY),
        row("user", SECOND),
        row("user", "Synthetic runtime context after new message"),
    ]
    validate_context({"contents": rows}, 1)
    facts = classify({"contents": rows})
    assert facts["contents"][2]["controlled_markers"]["second"] == 1
    for invalid in [
        [rows[1], rows[0], *rows[2:]],
        [rows[0], rows[2], rows[1]],
        rows + [row("user", SECOND)],
        [*rows[:2], row("model", SECOND), rows[3]],
        rows + [row("user", SECOND_REPLY)],
    ]:
        with pytest.raises(ValueError):
            validate_context({"contents": invalid}, 1)
