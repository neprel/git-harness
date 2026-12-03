"""SOURCE-ONLY proposal inventory; no fixture/product mutation or Native run."""
import ast
import hashlib
import json
import subprocess

from git_harness.defaults import DEFAULTS
from git_harness.validation import duration

base='c8ef83de'
path='works/tests/native/pi/controller.py'
source=subprocess.check_output(['git','show',base+':'+path]).decode()
module=ast.parse(source)
main=next(n for n in module.body if isinstance(n,ast.Try))
calls=sorted((n for n in ast.walk(main) if isinstance(n,ast.Call)),key=lambda n:n.lineno)
def named(name):
    return [n for n in calls if isinstance(n.func,ast.Name) and n.func.id==name]
def method(name):
    return [n for n in calls if isinstance(n.func,ast.Attribute) and n.func.attr==name]
core=[{'line':n.lineno,'command':n.args[0].value} for n in named('core')]
counts={'core_calls':len(core),'direct_positive_cli':len(named('run_process')),
        'owned_views':len(named('View')),'default_wait_calls':len(method('wait'))+len(method('wait_reload_complete')),
        'probe_waits':sum(isinstance(n.args[0],ast.Name) and n.args[0].id=='idle' or any(isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='idle' for c in ast.walk(n.args[0])) for n in method('wait')),
        'direct_busy_probe':len(named('state')),'native_commands':len(method('command')),
        'native_quits':len(method('quit')),'wrong_owner_negative':len(named('deliver')),
        'timer_ended_wait':len(named('ended_timer')),'full_client_pin_checks':len(method('client_files')),
        'local_history_snapshots':len(method('snapshot'))}
assert counts=={'core_calls':11,'direct_positive_cli':1,'owned_views':2,'default_wait_calls':9,
                'probe_waits':5,'direct_busy_probe':1,'native_commands':1,'native_quits':2,
                'wrong_owner_negative':1,'timer_ended_wait':1,'full_client_pin_checks':2,'local_history_snapshots':6},counts
positive=duration(DEFAULTS.timeout)
command=positive+5
terms={'owned_setup_and_local_work_reserve':2*45,
       'positive_cli_wrappers':12*command,
       'nonstartup_wait_windows':(9-2)*20,
       'probe_wait_tail_and_direct_busy':(5+1)*positive,
       'reload_and_quit_echo':(1+2)*5,
       'normal_native_exits':2*10,
       'wrong_owner_negative':5,
       'timer_death_observation':3}
controller=sum(terms.values())
# Existing150 capsule -125 controller includes unchanged cleanup15 + residual10.
margin=150-125
capsule=controller+margin
runner=capsule+positive
hold=command+20+positive+command
assert (positive,command,controller,capsule,runner,hold)==(15,20,603,628,643,75)
print(json.dumps({'status':'proposal_only_not_implemented','base':base,'controller_source_sha256':hashlib.sha256(source.encode()).hexdigest(),
                  'core_calls':core,'source_counts':counts,'selected_reserve_terms_seconds':terms,
                  'proposed':{'positive':positive,'command_wrapper':command,'controller':controller,'capsule':capsule,'runner':runner,'provider_hold':hold},
                  'capsule_existing_margin_preserved':margin,'provider_hold_overlaps_counted_controller_work':True,
                  'actor45_reserve_is_reused_fixture_policy_not_measured_SLA':True,
                  'predicate_tail_charged_once_per_probing_wait_not_per_poll':True,
                  'native_client_invocations':0,'source_mutations':0},indent=2))
