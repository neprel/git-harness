"""Only query supported flags and preserve explicit raw frame; no native changes."""
import ast
import copy
import json
import subprocess
from pathlib import Path

ROOT=Path.cwd().parent
BASE='8400259ba864de3526e6961e4ade78996583f456'
path='works/src/git_harness/tmux.py'
old=ast.parse(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT))
new=ast.parse((ROOT/path).read_text())
restored=copy.deepcopy(new)
class Restore(ast.NodeTransformer):
    def visit_Assign(self,node):
        if len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in {'syntax','command','paste_flags'}:
            return None
        return self.generic_visit(node)
    def visit_If(self,node):
        if ast.unparse(node.test)=='command is None or \'r\' not in command[1]':
            assert len(node.body)==1 and isinstance(node.body[0],ast.Return)
            assert ast.unparse(node.body[0].value)=="DeliveryResult(DeliveryStatus.UNAVAILABLE, 'tmux operation failed', 'tmux')"
            return None
        return self.generic_visit(node)
    def visit_List(self,node):
        if any(isinstance(item,ast.Starred) and ast.unparse(item.value)=='paste_flags' for item in node.elts):
            assert ast.unparse(node)=="['paste-buffer', *paste_flags, '-b', buffer, '-t', pane]"
            node.elts[1]=ast.Constant('-r')
        return self.generic_visit(node)
assert ast.dump(Restore().visit(restored),include_attributes=False)==ast.dump(old,include_attributes=False)
changed=subprocess.check_output(['git','diff',BASE,'--name-only','--','works/src','works/tests/native','works/tests/support','works/scripts','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert changed==[path],changed
checks={'whole_tmux_AST_restores_by_removing_only_capability_query_parse_flags_and_paste_flag':True,'owner_foreground_pane_safe_original_payload_control_rejection_uncertainty_Enter_cleanup_identical':True,'all_other_runtime_Native_helpers_parser_matcher_deadlines_profiles_exact':True,'all_Native_fixtures_accepted_Channels_runner_remaining_selector_workflow_specs_exact':True,'no_version_guess_new_dependency_retry_or_conditional_p_framing':True}
print(json.dumps(dict(baseline=BASE,checks=checks,new_tmux_queries=1,query_before_buffer_or_input=True,native_queries_added=0),indent=2))
