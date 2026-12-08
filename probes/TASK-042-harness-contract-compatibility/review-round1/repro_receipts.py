"""Reviewer-only compatibility controls using ordinary submitted fixtures."""
import json
from dataclasses import replace
from pathlib import Path
from git_harness import session as core
from git_harness.harnesses.antigravity import runtime
from git_harness.harnesses.antigravity.adapter import Adapter
from git_harness.harnesses.claude import channel_binding as binding
from tests.unit.test_antigravity_integration import source
from tests.unit.test_claude_channel import registered


def test_old_antigravity_v1_owner_survives_next_same_native_callback(source, monkeypatch):
    monkeypatch.setattr(core, "process_alive", lambda identity: True)
    observed = runtime.observe(source.payload).session
    value = runtime.context(observed)
    value.pop("executable")
    old = replace(observed, owner=replace(observed.owner,
        runtime_id="antigravity-owned-v1:" + json.dumps(value,sort_keys=True,separators=(",",":"))))
    view_path = Path(value["view"])
    view = json.loads(view_path.read_text());view.pop("executable");view_path.write_text(json.dumps(view))
    target = core.Target(Path(value["target"]), source.work)
    before = core.register(target, old, Adapter(), 2)
    assert runtime.current(old, 1).available
    source.callback[0] += 1
    fresh = runtime.observe(source.payload).session
    after = core.register(target, fresh, Adapter(), 2)
    assert after["agent_id"] == before["agent_id"]
    assert core.native_session(target,after).owner.runtime_id == old.owner.runtime_id


def test_claude_release_observation_alone_is_not_parent_authority(registered, monkeypatch):
    r=registered
    changed=replace(r.binding,client_version="new-observed-release")
    monkeypatch.setattr(binding,"capture",lambda timeout:changed)
    binding.revalidate(r.binding,2)


def test_claude_channel_refresh_retains_opaque_origin_across_release_observation(registered, monkeypatch):
    r=registered
    changed=replace(r.binding,client_version="new-observed-release")
    monkeypatch.setattr(binding,"capture",lambda timeout:changed)
    refreshed=binding.publish(changed,r.server.url,r.adapter,{"claude":r.adapter},2)
    assert refreshed.owner == r.native.owner
    assert refreshed.history_context == r.native.history_context
