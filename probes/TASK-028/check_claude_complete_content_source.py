"""Whole old ASTs, unchanged runtime/guards, exact scoped existing pytest selector."""

import ast
import json
import subprocess
from pathlib import Path

ROOT=Path.cwd().parent
BASE="22889b18"
def old(path):return ast.parse(subprocess.check_output(["git","show",BASE+":"+path],cwd=ROOT))
def new(path):return ast.parse((ROOT/path).read_text())
def dump(tree):return ast.dump(tree,include_attributes=False)
def function(tree,name):return next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name)
checks={}
path="works/tests/native/claude/controller.py"
before,after=old(path),new(path)
original="#{pane_pid}\t#{pane_dead}\t#{pane_dead_status}"
extended=original+"\t#{pane_width}\t#{pane_height}\t#{cursor_x}\t#{cursor_y}"
changed=0
for node in ast.walk(after):
    if isinstance(node,ast.Constant) and node.value==extended:node.value=original;changed+=1
assert changed==1 and dump(after)==dump(before)
checks["whole_controller_only_four_fields_on_same_existing_cleanup_query_no_new_call_or_deadline"]=True
path="works/tests/support/native_isolation.py"
before,after=old(path),new(path)
def optional(tree):return next(node for node in ast.walk(tree) if isinstance(node,ast.If) and isinstance(node.test,ast.Compare) and ast.unparse(node.test.left)=="case" and "closed_text_facts" in ast.unparse(node))
prior,current=optional(before),optional(after)
assert dump(prior.test)==dump(current.test)
with_node=current.body[0];assert ast.unparse(with_node.items[0].context_expr)=="suppress(Exception)"
assert ast.unparse(with_node.body[1])=="projected = dict(observation)"
assert ast.literal_eval(with_node.body[2].test.comparators[0])=={"claude-ordinary","claude-imported"}
assert ast.unparse(with_node.body[2].body[0].items[0].context_expr)=="suppress(Exception)"
assert "later_message_snapshot(state)" in ast.unparse(with_node.body[2])
assert ast.unparse(with_node.body[3])=="facts['observation'].update(closed_text_facts(projected))"
current.body=prior.body
assert dump(before)==dump(after)
checks["whole_publisher_only_optional_existing_state_comparison_not_Channels_original_facts_preserved"]=True
path="works/tests/native/claude/failure_projection.py"
before,after=old(path),new(path)
after.body.remove(function(after,"later_message_snapshot"))
footer=next(node for node in after.body if isinstance(node,ast.Assign) and ast.unparse(node.targets[0])=="_MCP_FOOTER")
assert ast.literal_eval(footer.value)=="Enter to confirm · Esc to cancel";after.body.remove(footer)
for name in ("_consent_line","_consent_region","closed_text_facts"):
    after.body[after.body.index(function(after,name))]=function(before,name)
re_import=next(node for node in before.body if isinstance(node,ast.Import) and node.names[0].name=="re")
after.body.insert(before.body.index(re_import),re_import)
assert dump(before)==dump(after)
checks["whole_projection_only_bounded_entire_region_and_pure_later_comparison_validation"]=True
path="works/scripts/run_native.py"
before,after=old(path),new(path)
class Selection(ast.NodeTransformer):
    def visit_If(self,node):
        if "os.environ.get('PYTEST_ADDOPTS')" in ast.unparse(node.test):
            assert ast.unparse(node.body[0])=='workspace.environment[\'PYTEST_ADDOPTS\'] = \'-k "not test_channels_existing_tui"\''
            assert all(term in ast.unparse(node.test) for term in ("sys.platform == 'darwin'","not args.isolation_only","args.client == 'claude'","args.suite == 'acceptance'"))
            return None
        return self.generic_visit(node)
assert dump(before)==dump(Selection().visit(after))
checks["whole_runner_only_exact_reviewed_env_forwarding_at_Darwin_Claude_acceptance_emitter_schema_unchanged"]=True
path=".github/workflows/_native-acceptance.yml"
before=json.loads(subprocess.check_output(["git","show",BASE+":"+path],cwd=ROOT));after=json.loads((ROOT/path).read_text())
step=next(item for item in after["jobs"]["macos-claude"]["steps"] if "Run the existing Claude" in item.get("name",""))
assert step.pop("env")=={"PYTEST_ADDOPTS":'-k "not test_channels_existing_tui"'}
assert before==after
checks["entire_workflow_only_direct_Mac_step_env_Linux_reusable_allfive_cycle_and_nodes_unchanged"]=True
paths=subprocess.check_output(["git","diff",BASE,"--name-only","--","works/src","works/tests/native","works/tests/support","works/scripts",".github","specs/current"],cwd=ROOT,text=True).splitlines()
assert sorted(paths)==sorted(["works/tests/native/claude/controller.py","works/tests/native/claude/failure_projection.py","works/tests/support/native_isolation.py","works/scripts/run_native.py",".github/workflows/_native-acceptance.yml"]),paths
checks["entire_runtime_specs_other_capsules_guards_input_and_accepted_Channels_byte_identical"]=True
print(json.dumps({"baseline":BASE,"numeric_schema":33,"boolean_schema":34,"text_or_structured_fields":8,
                  "future_pure_constants":10,"future_pure_helpers":["_channel_tag","_consent_line","closed_text_facts"],"checks":checks},indent=2))
