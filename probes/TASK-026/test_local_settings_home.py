import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from local_settings_home import compare_home  # noqa: E402


def test_native_serialization_difference_is_distinct_from_a_changed_user_command():
    original = {"modelProvider": "gemini", "statusLine": {"command": "printf user", "padding": 1}}
    before = json.dumps(original).encode()
    after = json.dumps(original, indent=2).encode() + b"\n"
    facts = compare_home(before, after, "/project/local.json")
    assert not facts["bytes_equal"] and facts["json_equal"]
    assert facts["difference_kind"] == "serialization_only"
    assert facts["original_user_configuration_preserved"]
    original["statusLine"]["command"] = "changed"
    facts = compare_home(before, json.dumps(original).encode(), "/project/local.json")
    assert not facts["original_user_configuration_preserved"]
    assert not facts["original_status_fields_equal"]["command"]


def test_new_native_keys_are_bounded_hashed_and_never_export_values_or_our_override():
    original = {"modelProvider": "gemini", "statusLine": {"command": "printf user"}}
    before = json.dumps(original).encode()
    after = json.dumps({**original, "nativeNewKey": "PRIVATE_VALUE"}).encode()
    facts = compare_home(before, after, "/project/local.json")
    assert facts["added_key_count"] == 1 and facts["original_user_configuration_preserved"]
    assert "PRIVATE_VALUE" not in json.dumps(facts)
    original["statusLine"]["command"] = "git-harness:managed-antigravity: /project/local.json"
    facts = compare_home(before, json.dumps(original).encode(), "/project/local.json")
    assert not facts["our_marker_absent"] and not facts["local_override_path_absent"]
    assert not facts["original_user_configuration_preserved"]
