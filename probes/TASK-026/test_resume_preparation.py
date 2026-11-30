"""Exact-ID candidate/controller/statusline source checks; never executes Native."""

import importlib
import io
import json
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parent))
    monkeypatch.syspath_prepend(str(Path(__file__).parents[2] / "works"))
    return tuple(
        importlib.import_module(name)
        for name in ("resume_fixture", "resume_candidate", "resume_probe", "resume_statusline")
    )


def test_exclusive_candidate_retains_exact_original_and_canonical_prefix(modules, tmp_path):
    from git_harness.harnesses.antigravity.history import decode

    f, candidate, _, _ = modules
    root, output = tmp_path / "profile", tmp_path / "out"
    (root / "work").mkdir(parents=True)
    output.mkdir()
    sid, trajectory = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
    result = candidate.install(root, output, sid, trajectory)
    path = root / "home/.gemini/antigravity-cli/conversations" / (sid + ".db")
    before = path.read_bytes()
    assert before == (output / "candidate.db").read_bytes()
    assert [(x.role.value, x.content.text) for x in decode(before, sid).events] == [
        ("user", f.SEED),
        ("assistant", f.REPLY),
    ]
    assert (output / "candidate.jsonl").read_bytes().count(b"\n") == 2
    assert result["installed_exclusively"] and not result["native_admission_verified"]
    with pytest.raises(FileExistsError):
        candidate.install(root, output, sid, trajectory)
    assert path.read_bytes() == before


def test_resume_fixture_requires_loaded_prior_context_and_one_new_turn(modules):
    import urllib.error
    import urllib.request

    f, _, _, _ = modules
    rows = [
        {"role": "user", "parts": [{"text": f.SEED}]},
        {"role": "model", "parts": [{"text": f.REPLY}]},
        {"role": "user", "parts": [{"text": f.SECOND}]},
    ]
    f.validate_seed({"contents": rows}, 0)
    with pytest.raises(ValueError):
        f.validate_seed({"contents": rows[1:]}, 0)
    with f.fixture() as server:
        server.main_ready.set()
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}" + f.PREFIX + ":generateContent",
            data=json.dumps({"contents": rows}).encode(),
            headers={"x-goog-api-key": f.KEY},
        )
        with urllib.request.urlopen(request, timeout=2) as response:
            assert (
                json.load(response)["candidates"][0]["content"]["parts"][0]["text"]
                == f.SECOND_REPLY
            )
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.urlopen(request, timeout=2)
        assert server.main == 1 and server.refused.is_set()


def test_selection_facts_do_not_export_native_summary_or_cache_values(modules, tmp_path):
    import sqlite3
    from contextlib import closing

    observe = importlib.import_module("resume_selection").observe
    assert not any(item["exists"] for item in observe(tmp_path).values())
    profile = tmp_path / "home/.gemini/antigravity-cli"
    profile.mkdir(parents=True)
    with closing(sqlite3.connect(profile / "conversation_summaries.db")) as db:
        db.execute("CREATE TABLE conversation_summaries(id text,title text)")
        db.execute("INSERT INTO conversation_summaries VALUES('private','DO_NOT_EXPORT')")
        db.commit()
    (profile / "jetbox_summaries_proto.pb").write_bytes(b"DO_NOT_EXPORT")
    result = observe(tmp_path)
    assert result["conversation_summaries.db"]["count"] == 1
    assert "DO_NOT_EXPORT" not in json.dumps(result)


@pytest.mark.parametrize("match", [True, False])
def test_statusline_records_only_selected_fields_and_verifies_native_origin(
    modules, monkeypatch, tmp_path, capsys, match
):
    _, _, _, observer = modules
    root, output = tmp_path / "profile", tmp_path / "out"
    root.mkdir()
    output.mkdir()
    (root / "owner.json").write_text("{}")
    sid = "11111111-1111-4111-8111-111111111111"
    value = {
        "conversation_id": sid,
        "session_id": sid if match else "other",
        "cwd": str(root / "work"),
        "agent_state": "idle",
        "version": "1.5.20",
        "email": "DO_NOT_EXPORT_ACCOUNT_VALUE",
        "quota": {"private": "DO_NOT_EXPORT"},
    }
    monkeypatch.setattr(observer, "ROOT", root)
    monkeypatch.setattr(observer, "OUTPUT", output)
    monkeypatch.setattr(observer, "verified_origin", lambda p: p["conversationId"] == sid)
    monkeypatch.setattr(
        observer.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(json.dumps(value).encode()))
    )
    observer.main()
    text = next(output.glob("statusline-*.json")).read_text()
    assert "DO_NOT_EXPORT" not in text
    assert json.loads(text)["origin_verified"] is match
    assert capsys.readouterr().out == "\n"


def test_actual_resume_controller_uses_active_statusline_id_and_no_prompt_for_discovery(
    modules, monkeypatch, tmp_path
):
    from git_harness.delivery import DeliveryResult, DeliveryStatus
    from git_harness.harnesses.antigravity import delivery

    f, candidate, probe, _ = modules
    helper = importlib.import_module("busy_only_history")
    actual_snapshot = helper.snapshot
    root, output = tmp_path / "profile", tmp_path / "out"
    output.mkdir()
    calls = []
    sid, trajectory = "11111111-1111-4111-8111-111111111111", "22222222-2222-4222-8222-222222222222"
    actual_install = candidate.install
    monkeypatch.setattr(candidate, "install", lambda r, o: actual_install(r, o, sid, trajectory))

    class Renderer:
        def capture(self):
            return "Gemini API key\nGemini 3.8 Flash · low\n" + (
                f.SECOND_REPLY if calls else f.REPLY
            )

    class View:
        status, pid, birth = None, 100, 5.0
        output = b""
        renderer = Renderer()

        def __init__(self, argv, env, cwd):
            assert argv[-2:] == ["--conversation", sid]
            assert (output / "candidate.db").exists()
            (output / "statusline-1.json").write_text(
                json.dumps(
                    {
                        "origin_verified": True,
                        "conversation_id": sid,
                        "state": "idle",
                    }
                )
            )

        def pump(self):
            pass

        def screen(self):
            return self.renderer.capture()

        def close(self):
            self.status = -9
            return True

    server = SimpleNamespace(
        server_port=1,
        main=1,
        discovery=0,
        requests=[],
        rejected=[],
        fixed_auxiliary=[],
        main_ready=SimpleNamespace(set=lambda: None),
        refused=SimpleNamespace(is_set=lambda: False),
    )

    @contextmanager
    def fixture():
        yield server

    def send(request):
        assert request.session.session_id == sid and request.message == f.SECOND
        calls.append(request)
        (output / "hook-Stop-1.json").write_text(
            json.dumps({"origin_verified": True, "conversation_id": sid})
        )
        return DeliveryResult(DeliveryStatus.ACCEPTED, "test echo receipt", "native")

    def snapshot(path, prefix=None):
        report = actual_snapshot(path, prefix)
        if calls:
            report["codec"]["events"] = probe.expected_turns()
        return report

    monkeypatch.setattr(probe, "ROOT", root)
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(probe, "consent", lambda *a: None)
    monkeypatch.setattr(probe.os, "write", lambda *a: pytest.fail("no manufactured prompt"))
    monkeypatch.setattr(delivery, "send", send)
    monkeypatch.setattr(helper, "snapshot", snapshot)
    monkeypatch.setitem(
        probe.sys.modules,
        "ready_fixture",
        SimpleNamespace(KEY=f.KEY, SELECTOR=f.SELECTOR, fixture=fixture),
    )
    monkeypatch.setitem(
        probe.sys.modules, "tests.native.claude.channel_controller", SimpleNamespace(View=View)
    )
    assert probe.controller() == 0 and len(calls) == 1
    report = json.loads((output / "terms.json").read_text())
    assert report["native_prefix_same"] and report["completed_prefix_rows"] == 2
    assert report["resume_statusline"]["conversation_id"] == sid


@pytest.mark.parametrize(
    "missing", [None, "api", "history", "reply", "identity", "statusline", "prefix"]
)
def test_resume_capsule_requires_context_history_and_statusline_separately(
    modules, monkeypatch, tmp_path, missing
):
    from tests.support import native_isolation

    _, _, probe, _ = modules
    output = tmp_path / "out"
    monkeypatch.setattr(probe, "OUTPUT", output)
    monkeypatch.setattr(probe, "guard", lambda: None)
    monkeypatch.setattr(probe.resource, "setrlimit", lambda *a: None)
    monkeypatch.setattr(probe, "__file__", str(tmp_path / "resume_probe.py"))
    (tmp_path / "resume-manifest.json").write_text(json.dumps({"inputs": {}}))
    monkeypatch.setattr(native_isolation, "enable_loopback", lambda: None)
    observation = {
        "native_send": {
            "attempted": True,
            "result": {"status": "uncertain" if missing == "api" else "accepted"},
        },
        "completed_send_turn": True,
        "saw_api_reply": missing != "reply",
        "verified_ids": ["current", "other"] if missing == "identity" else ["current"],
        "history": {
            "codec": {"events": probe.expected_turns()[: 2 if missing == "history" else 4]}
        },
        "resume_statusline": {"origin_verified": missing != "statusline"},
        "native_prefix_same": missing != "prefix",
    }

    def audited(argv, **kwargs):
        kwargs["trace"].write_bytes(b"1 connect(AF_UNIX) = 0\n")
        (output / "terms.json").write_text(json.dumps(observation))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(native_isolation, "run_audited_client", audited)
    assert probe.capsule() == (0 if missing is None else 1)
    assert json.loads((output / "capsule.json").read_text())["acceptance"] is False
