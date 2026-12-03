"""Private cycle profiles reuse the five accepted adapter/provider recipes."""

import json
import secrets
import sys
from pathlib import Path

from git_harness.harnesses import HARNESSES
from git_harness.harnesses.antigravity import history as gemini_history
from git_harness.harnesses.antigravity import selection
from git_harness.harnesses.base import (
    ConfigureRequest,
    ConfigureResult,
    ReadHistoryRequest,
    WriteHistoryRequest,
)
from git_harness.history import (
    EventKind,
    HistoryStore,
    MessageContent,
    PortableEvent,
    ProjectionBoundary,
    Provenance,
    Role,
    SourceIdentity,
)
from git_harness.invocation import installed_invocation
from tests.native.claude.capsule import configure_owned_hooks
from tests.native.cycle_protocol import CLAUDE, REPLIES, UNRELATED, USERS
from tests.support.workspace import Workspace


def prepare(root, manifest, provider_url):
    workspace = Workspace(root)
    workspace.work = workspace.work / "agents/developer/1"
    workspace.work.mkdir(parents=True)
    env = workspace.environment
    for name, record in manifest["clients"].items():
        (workspace.bin / ("agy" if name == "antigravity" else name)).symlink_to(
            record["executable"]
        )
    env.update(
        PATH=(
            f"{workspace.bin}:{Path(sys.executable).parent}:"
            f"{Path(manifest['node']['directory']) / 'bin'}"
            ":/usr/local/bin:/usr/bin:/bin"
        ),
        TERM="xterm-256color",
        COLORTERM="truecolor",
        LANG="C.UTF-8",
        LC_ALL="C.UTF-8",
        GIT_HARNESS_DIR=".sessions",
        GIT_HARNESS_FILE="cycle.json",
        FIXTURE_API_KEY="local-dummy",
        ANTHROPIC_API_KEY="local-dummy",
        ANTHROPIC_MODEL=CLAUDE["model"],
        ANTHROPIC_BASE_URL=provider_url,
        DISABLE_TELEMETRY="1",
        DISABLE_ERROR_REPORTING="1",
        DISABLE_AUTOUPDATER="1",
        CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
        CLAUDE_CODE_DISABLE_OFFICIAL_MARKETPLACE_AUTOINSTALL="1",
        OPENCODE_DISABLE_MODELS_FETCH="1",
        OPENCODE_DISABLE_AUTOUPDATE="1",
        PI_OFFLINE="1",
        PI_SKIP_VERSION_CHECK="1",
        AGY_CLI_DISABLE_AUTO_UPDATE="true",
        GEMINI_API_KEY="local-dummy",
        GOOGLE_GEMINI_BASE_URL=provider_url,
    )
    token = secrets.token_urlsafe(32)
    env.update(ANTIGRAVITY_SERVER_CSRF_TOKEN=token, ANTIGRAVITY_CSRF_TOKEN=token)
    Path(env["CODEX_HOME"], "config.toml").write_text(
        'model = "fixture-model"\nmodel_provider = "fixture"\n'
        "check_for_update_on_startup = false\n"
        "[analytics]\nenabled = false\n[feedback]\nenabled = false\n"
        '[otel]\nexporter = "none"\ntrace_exporter = "none"\nmetrics_exporter = "none"\n'
        "[features]\nhooks = true\nremote_models = false\nplugins = false\n"
        "remote_plugin = false\nrecommended_plugins = false\n"
        '[model_providers.fixture]\nname = "Cycle fixed loopback"\n'
        f'base_url = "{provider_url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
        'wire_api = "responses"\nrequires_openai_auth = false\n'
    )
    Path(env["CLAUDE_CONFIG_DIR"], "settings.json").write_text(
        json.dumps({"forceLoginMethod": "gateway", "forceLoginGatewayUrl": provider_url})
    )
    config = workspace.work / "opencode.json"
    config.write_text(
        json.dumps(
            {
                "model": "fixture/test",
                "warming": False,
                "disabled_providers": ["opencode"],
                "providers": {
                    "fixture": {
                        "package": "@opencode/ai/providers/openai-compatible",
                        "settings": {"apiKey": "local-dummy", "baseURL": provider_url + "/v1"},
                        "models": {"test": {"limit": {"context": 64000, "output": 4096}}},
                    }
                },
            }
        )
    )
    env["OPENCODE_CONFIG"] = str(config)
    agent = Path(env["PI_CODING_AGENT_DIR"])
    (agent / "settings.json").write_text(
        json.dumps({"defaultProvider": "fixture", "defaultModel": "test"})
    )
    (agent / "models.json").write_text(
        json.dumps(
            {
                "providers": {
                    "fixture": {
                        "baseUrl": provider_url + "/v1",
                        "api": "openai-completions",
                        "apiKey": "local-dummy",
                        "models": [
                            {
                                "id": "test",
                                "name": "Cycle fixed provider",
                                "reasoning": False,
                                "input": ["text", "image"],
                                "contextWindow": 64000,
                                "maxTokens": 4096,
                                "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0},
                            }
                        ],
                    }
                }
            }
        )
    )
    # Accepted initialized-profile precondition, built from fixture data only.
    # Its unrelated fixture conversation is never cycle context or owner.
    profile = Path(env["HOME"]) / ".gemini/antigravity-cli"
    (profile / "conversations").mkdir(parents=True)
    (profile / "settings.json").write_text(
        json.dumps(
            {
                "modelProvider": "gemini",
                "statusLine": {
                    "type": "command",
                    "command": "printf TASK015_PRIVATE_STATUS",
                    "stack_with_default": True,
                },
            }
        )
    )
    sid, trajectory, stamp = (
        "15000000-0000-4000-8000-000000000001",
        "15000000-0000-4000-8000-000000000002",
        "2026-12-01T00:00:00Z",
    )
    old = PortableEvent(
        "old",
        Provenance("fixture", "unrelated-profile", 0),
        EventKind.MESSAGE,
        MessageContent(UNRELATED),
        Role.USER,
    )
    data, _ = gemini_history.serialize_candidate((old,), sid, trajectory, workspace.work, stamp)
    selection.publish_fresh(profile, data, sid, trajectory, workspace.work, stamp)
    for adapter in HARNESSES.values():
        request = ConfigureRequest(workspace.work, workspace.work, env, installed_invocation())
        if adapter.name == "claude":
            # This cycle uses the owned history mode, not Channels delivery.
            configure_owned_hooks(request)
        else:
            result = adapter.configure(request)
            assert isinstance(result, ConfigureResult), adapter.name
    return workspace


def seed_source(target, environment, *, prior_turns=1, timeout=10):
    """Native-format fixture, then actual Core launch; no fake registration owner."""
    assert prior_turns in {1, 5}
    entries = tuple(
        pair
        for turn in range(prior_turns)
        for pair in ((USERS[turn], Role.USER), (REPLIES[turn], Role.ASSISTANT))
    )
    values = tuple(
        PortableEvent(
            f"fixture-{index}",
            Provenance("fixture", "cycle-baseline", index),
            EventKind.MESSAGE,
            MessageContent(body),
            role,
        )
        for index, (body, role) in enumerate(entries)
    )
    adapter = HARNESSES["codex"]
    written = adapter.write_history(
        WriteHistoryRequest(
            target.launch_directory,
            environment,
            values,
            ProjectionBoundary(0, len(values), values[-1].event_id),
            timeout,
        )
    )
    assert written.verified
    decoded = adapter.read_history(ReadHistoryRequest(written.session, timeout))
    assert [event.content for event in decoded.events] == [event.content for event in values]
    with HistoryStore(target).writer(create=True, timeout=timeout) as writer:
        snapshot = writer.checkpoint(
            SourceIdentity("codex", written.session.session_id),
            decoded.events,
            decoded.cursor,
            initialize_source=True,
            history_context=written.session.history_context,
        )
    assert len(snapshot.events) == len(values)
    return written.session.session_id
