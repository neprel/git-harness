"""Read immutable evidence only. Never start a native client or container."""
import ast
import hashlib
import json
import re
import subprocess


def blob(path):
    return subprocess.check_output(["git", "show", "e01ccc9:probes/TASK-014/" + path])


manifest = json.loads(blob("discovery-manifest.json"))
for name, digest in manifest["files"].items():
    assert hashlib.sha256(blob(name)).hexdigest() == digest
source_manifest = json.loads(blob("discovery-source.json"))
for path, digest in source_manifest["files"].items():
    assert hashlib.sha256(blob(path)).hexdigest() == digest
foundation = subprocess.check_output(["git", "show", "a65334f:works/tests/support/native_isolation.py"])
assert hashlib.sha256(foundation).hexdigest() == "60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950"
namespace = {}
exec(compile(foundation, "immutable-audit-definitions", "exec"), namespace)
cases = []
launches = 0
for directory, script, controller, expected_exit in [
    ("native-discovery", "native-discovery-exact.py", "pty-discovery-initial-exact.py", 1),
    ("native-discovery-remaining", "native-discovery-remaining-exact.py", "pty-discovery-controller.py", 0),
]:
    data = blob(script)
    tree = ast.parse(data)
    compile(data, script, "exec")
    compile(blob(controller), controller, "exec")
    embedded_controller = next(ast.literal_eval(n.args[0]).encode() for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "write_text" and ast.unparse(n.func.value) == "Path('/tmp/pty-controller.py')")
    assert embedded_controller == blob(controller)
    extension = next(ast.literal_eval(n.value).encode() for n in ast.walk(tree) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EXTENSION_SOURCE" for t in n.targets))
    assert extension == blob("recorder-discovery.ts")
    modules = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "EXPECTED_MODULES" for t in n.targets))
    assert len(modules) == 165
    for path, digest in modules.items():
        assert hashlib.sha256(blob("npm-source/" + path)).hexdigest() == digest
    driver = json.loads(blob(directory + "/driver.json"))
    assert driver["script_sha256"] == hashlib.sha256(data).hexdigest()
    assert driver["driver_sha256"] == hashlib.sha256(blob("run-native-probe.py")).hexdigest()
    assert driver["exit"] == expected_exit and driver["container_removed"]
    assert driver["mounts"] == [] and driver["network"] == "none"
    report = json.loads(blob(directory + "/report.json"))
    assert report["provider_requests"] == 0 and report["provider_rejections"] == []
    launches += len(report["native_root_commands"])
    case_names = ["discovery-developer-1-default"] if expected_exit else [r["case"] for r in report["discovery_cases"]]
    for case in case_names:
        state = json.loads(blob(directory + "/" + case + "-tui-controller.json"))
        raw = blob(directory + "/" + case + "-tui-output.bin")
        rendered = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", raw.decode(errors="replace"))
        assert "pi v0.80.6" in rendered and state["cwd"] in rendered
        namespace["audit_network"](blob(directory + "/" + case + ".trace").decode())
        if expected_exit:
            assert b"pi v0.80.6" not in raw
            assert state["forced_kill"] and state["exit"] == -9 and not state["actions"]
            assert not state["events"] and "startup_ready_observation_seconds" not in state
        else:
            assert not state["forced_kill"] and state["exit"] == 0 and state["startup_ready_observation_seconds"] >= 5
            if state["expected_extension"]:
                rows = state["events"]
                assert [r["kind"] for r in rows] == ["factory", "start", "shutdown"]
                assert all(r["pid"] == state["pid"] and r["birth"] == state["native_birth"] and r["cwd"] == state["cwd"] and r["loadedPath"] == report["extension_path"] and r["sourceSha256"] == report["extension_sha256"] for r in rows)
                assert rows[1]["contextCwd"] == state["cwd"] and rows[2]["reason"] == "quit"
                assert state["arguments"][-2:] == ["-e", report["extension_path"]]
            else:
                assert not state["events"] and "-e" not in state["arguments"]
        cases.append({"case": case, "exit": state["exit"], "forced_kill": state["forced_kill"], "observed_seconds": state.get("startup_ready_observation_seconds"), "extension": state["expected_extension"]})
assert launches == 4
print(json.dumps({"checkpoint": "e01ccc9", "review_scope": "source/evidence only; zero new native launches", "manifest_and_embedded_source_hashes_verified": True, "retained_traces_pass_unchanged_audit_parser": True, "recorded_native_launches": launches, "cases": cases}, indent=2))
