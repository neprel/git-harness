# Current suite pre-Native artifact-copy failure

Accepted suite source f4ac81a2/7cd0a60a, wheel641b958f/111exact sources,
manifestf5361e9b. First execute-mode driver stopped BEFORE provision/controller/
Native invocation: docker cp preserved host owner, then cap-drop-ALL chmod returned
EPERM on /opt/task026/agy. native_attempts0 is accurate. No model, hook, durability,
normal-exit or actual suite claim. Driver evidence in current-suite-native-result/.
Container1bfbb97f removed0/absence verified; missing pytest export is expected because
pytest never started. Original failure and source remain in Git.

Correct ONLY artifact installation: same known prior tar recipe, explicit root0
owner/mode0700, tar --no-same-owner extraction. Data-only provision now runs also
in prepare mode, validates actual installed binary SHA; never executes Native.
Suite/controller/product/pin/wheel remain unchanged. New frozen driver input and
Native0 preparation-r4 precede a fresh corrected output. No unchanged retry.

Full portable post-Pi-count correction passes3152/13native deselected in96.01s,
branch-inclusive coverage89.85%; full Ruff/format289pass. Earlier3151+1failure
and count-only correction are retained. Root LICENSE SHA unchanged.
