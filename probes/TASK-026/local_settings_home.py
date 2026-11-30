"""Bounded original fixture-setting equality; never export Native values."""

import hashlib
import json

MARKER = "git-harness:managed-antigravity:"


def compare_home(before, after, local_path):
    original, final = json.loads(before), json.loads(after)
    if not isinstance(original, dict) or not isinstance(final, dict):
        raise ValueError("Native settings objects required")
    # Only the exact two controlled fixture keys are named/exported.
    if set(original) != {"modelProvider", "statusLine"}:
        raise ValueError("expected controlled original setting keys")
    fields = {key: final.get(key) == value for key, value in original.items()}
    status = final.get("statusLine", {})
    status_fields = {
        key: isinstance(status, dict) and status.get(key) == value
        for key, value in original["statusLine"].items()
    }
    canonical = json.dumps(final, sort_keys=True)
    absent_marker = MARKER not in canonical
    absent_local = str(local_path) not in canonical
    return {
        "bytes_equal": before == after,
        "json_equal": original == final,
        "known_original_fields_equal": fields,
        "original_status_fields_equal": status_fields,
        "added_key_hashes": sorted(
            hashlib.sha256(key.encode()).hexdigest() for key in set(final) - set(original)
        )[:64],
        "added_key_count": len(set(final) - set(original)),
        "removed_original_keys": sorted(set(original) - set(final)),
        "our_marker_absent": absent_marker,
        "local_override_path_absent": absent_local,
        "difference_kind": "none"
        if before == after
        else "serialization_only"
        if original == final
        else "native_phase_semantic_difference",
        "original_user_configuration_preserved": all(fields.values())
        and absent_marker
        and absent_local,
    }
