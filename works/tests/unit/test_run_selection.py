import pytest

from git_harness.commands import run
from git_harness.errors import GitHarnessError

pytestmark = pytest.mark.unit


@pytest.fixture
def terminal(monkeypatch):
    monkeypatch.setattr(run.sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(run.sys.stdout, "isatty", lambda: True)


@pytest.mark.parametrize(
    "explicit,saved,expected",
    [
        ("pi", {"harness": "claude"}, "pi"),
        (None, {"harness": "claude"}, "claude"),
    ],
)
def test_known_selection_does_not_prompt(monkeypatch, explicit, saved, expected):
    monkeypatch.setattr("builtins.input", lambda _: pytest.fail("unexpected prompt"))
    assert run.select_harness(explicit, saved) == expected


def test_new_interactive_selection(terminal, monkeypatch):
    prompts = []
    monkeypatch.setattr("builtins.input", lambda prompt: prompts.append(prompt) or "pi")
    assert run.select_harness(None, None) == "pi"
    assert len(prompts) == 1


@pytest.mark.parametrize("preview", [False, True])
def test_noninteractive_or_preview_requires_explicit_selection(monkeypatch, preview):
    monkeypatch.setattr(run.sys.stdin, "isatty", lambda: False)
    monkeypatch.setattr("builtins.input", lambda _: pytest.fail("unexpected prompt"))
    with pytest.raises(GitHarnessError, match="--harness"):
        run.select_harness(None, None, preview=preview)


def test_preview_never_prompts_on_terminal(terminal, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: pytest.fail("preview prompt"))
    with pytest.raises(GitHarnessError):
        run.select_harness(None, None, preview=True)


def test_unknown_choice_is_not_retried(terminal, monkeypatch):
    calls = []
    monkeypatch.setattr("builtins.input", lambda _: calls.append(1) or "other")
    with pytest.raises(GitHarnessError):
        run.select_harness(None, None)
    assert calls == [1]
