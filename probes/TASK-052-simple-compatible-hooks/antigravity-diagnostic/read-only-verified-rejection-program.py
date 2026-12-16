import json,sys,shlex
from pathlib import Path
sys.path.insert(0,"/workspace/works")
from git_harness.harnesses.antigravity import runtime
from git_harness.harnesses.antigravity.configuration import managed_arguments
from git_harness.activation import Budget
from git_harness.session import Target,read_registration,native_session
root=Path(Path("/diagnostic/fixture-root-path").read_text());owner=json.loads((root/"owner.json").read_text());cwd=Path(owner["cwd"]);target=Target(cwd/".sessions/chosen.json",cwd);session=native_session(target,read_registration(target))
command=json.loads((cwd/".agents/git-harness-antigravity-settings.json").read_text())["statusLine"]["command"]
args=managed_arguments(command);suffix=" 2>> "+shlex.quote(str(root/"status.stderr"));assert command.endswith(suffix)
base=command[:-len(suffix)];base_args=managed_arguments(base)
try:
 runtime.current(session,1)
 error=None
except Exception as failure:
 error={"type":type(failure).__name__,"reason":str(failure)}
result={"runtime_current_error":error,"actual_managed_arguments_count":len(args) if args is not None else None,"actual_mode":args[0] if args else None,"fixture_stderr_redirect_is_extra_tokens":args is not None and args[-2:]==["2>>",str(root/"status.stderr")],"unmodified_config_command_arguments_count":len(base_args) if base_args is not None else None,"unmodified_mode":base_args[0] if base_args else None,"settings_not_modified":True,"runtime_not_patched":True}
Path("/diagnostic/verified-rejection-facts.json").write_text(json.dumps(result,indent=2)+"\n");print(json.dumps(result))
