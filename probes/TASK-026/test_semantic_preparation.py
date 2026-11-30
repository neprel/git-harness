"""Unique controlled final-user binding, privacy and real Native-turn gate."""

import importlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    return importlib.import_module("semantic_fixture"), importlib.import_module("semantic_probe")


def value(module, text=None):
    return {
        "contents": [{"role": "user", "parts": [{"text": module.SEED if text is None else text}]}]
    }


@pytest.mark.parametrize("kind", ["exact", "wrapper", "parts", "context", "unset_role"])
def test_bounded_native_wrappers_preserve_unique_literal_user_binding(modules, kind):
    module, _ = modules
    current = value(module)
    if kind == "wrapper":
        current = value(module, "<native_user>\n" + module.SEED + "\n</native_user>")
    elif kind == "parts":
        current["contents"][-1]["parts"].insert(
            0, {"text": "controlled native context", "thought": False}
        )
    elif kind == "context":
        current["contents"].insert(
            0, {"role": "model", "parts": [{"text": "earlier native context"}]}
        )
        current["systemInstruction"] = {"parts": [{"text": "private context"}]}
    elif kind == "unset_role":
        current["contents"][-1].pop("role")
    module.validate_seed(current)


@pytest.mark.parametrize(
    "kind",
    [
        "missing",
        "duplicate",
        "reply",
        "nontext_seed",
        "final_model",
        "bad_text",
        "too_many_parts",
        "bad_role",
    ],
)
def test_no_unbound_or_malformed_request_gets_fixed_positive(modules, kind):
    module, _ = modules
    current = value(module)
    if kind == "missing":
        current = value(module, "other")
    elif kind == "duplicate":
        current["systemInstruction"] = {"parts": [{"text": module.SEED}]}
    elif kind == "reply":
        current["systemInstruction"] = {"parts": [{"text": module.REPLY}]}
    elif kind == "nontext_seed":
        current["contents"][-1]["parts"] = [{"functionCall": {"args": module.SEED}}]
    elif kind == "final_model":
        current["contents"][-1]["role"] = "model"
    elif kind == "bad_text":
        current["contents"][-1]["parts"][0]["text"] = 42
    elif kind == "too_many_parts":
        current["contents"][-1]["parts"] *= 65
    elif kind == "bad_role":
        current["contents"][-1]["role"] = "unknown"
    with pytest.raises(ValueError):
        module.validate_seed(current)


def test_real_local_http_accepts_bound_wrapper_but_rejects_duplicate_without_text_export(modules):
    from test_request_preparation import request

    module, _ = modules
    current = value(module, "PRIVATE_NATIVE_CONTEXT\n" + module.SEED)
    status, answer, server = request(module, current)
    assert status == 200 and server.main == 1 and module.REPLY.encode() in answer
    assert "PRIVATE_NATIVE_CONTEXT" not in json.dumps(server.requests)
    current["systemInstruction"] = {"parts": [{"text": module.SEED}]}
    status, answer, server = request(module, current)
    assert status == 400 and server.main == 0 and module.REPLY.encode() not in answer
    diagnostic = server.rejected[0]["diagnostic"]
    assert (
        diagnostic["stage"] == "semantic_seed_validation"
        and diagnostic["condition"] == "seed_count"
    )
    assert diagnostic["seed_occurrences"] == 2
    assert "PRIVATE_NATIVE_CONTEXT" not in json.dumps(server.rejected)


@pytest.mark.parametrize("assistant,verified", [(False, True), (True, True), (True, False)])
def test_fixed_http_reply_alone_is_not_native_assistant_proof(modules, assistant, verified):
    module, probe = modules
    turns = [{"role": "user", "text": module.SEED}]
    if assistant:
        turns.append({"role": "assistant", "text": module.REPLY})
    report = {
        "verified_ids": ["controlled-id"] if verified else [],
        "history": {"steps": [{"synthetic": turns}]},
    }
    assert probe.native_turns(report) is (assistant and verified)


@pytest.mark.parametrize("assistant", [False, True])
def test_actual_capsule_cannot_pass_without_native_history_turns(
    modules, monkeypatch, tmp_path, assistant
):
    from tests.support import native_isolation

    module, probe = modules
    output = tmp_path / "evidence"
    script = tmp_path / "semantic_probe.py"
    (tmp_path / "semantic-manifest.json").write_text(json.dumps({"inputs": {}}))
    monkeypatch.setattr(probe, "__file__", str(script))
    monkeypatch.setattr(probe.prior.case, "OUTPUT", output)
    monkeypatch.setattr(probe.prior.case, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    turns = [{"role": "user", "text": module.SEED}]
    if assistant:
        turns.append({"role": "assistant", "text": module.REPLY})

    def fake_tracer(argv, **kw):
        kw["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text(
            json.dumps(
                {"verified_ids": ["controlled-id"], "history": {"steps": [{"synthetic": turns}]}}
            )
        )
        return SimpleNamespace(returncode=0, stdout=b"", stderr=b"")

    monkeypatch.setattr(native_isolation, "run_audited_client", fake_tracer)
    assert probe.capsule() == (0 if assistant else 1)
    report = json.loads((output / "capsule.json").read_text())
    assert report["audit_status"] == "passed" and report["native_turns_verified"] is assistant
