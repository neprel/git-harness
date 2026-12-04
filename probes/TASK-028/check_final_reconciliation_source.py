"""Restore the accepted workflow by only the approved final standard selection."""
import copy
import json
import subprocess
from pathlib import Path

ROOT=Path.cwd().parent
BASE='4292542d11211014100c6067b571afc05d836863'
def source(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
path='.github/workflows/_native-acceptance.yml'
old=json.loads(source(path));ci=json.loads((ROOT/'.github/workflows/ci.yml').read_text());release=json.loads((ROOT/'.github/workflows/release.yml').read_text())
assert {p.name for p in (ROOT/'.github/workflows').glob('*.yml')}=={'ci.yml','release.yml'}
assert set(ci['jobs'])=={'portable','workflow-lint','native-versions','native-linux','native-macos'}
assert all('if' not in job for job in ci['jobs'].values())
old_ci=json.loads(source('.github/workflows/ci.yml'));restored=copy.deepcopy(ci)
assert restored['on'].pop('workflow_call')=={}
restored['jobs']=old_ci['jobs'];assert restored==old_ci
for key in ('portable','workflow-lint'):
    before=json.loads(source('.github/workflows/_portable.yml'))['jobs'][key]
    after=copy.deepcopy(ci['jobs'][key])
    if 'name' in before:after['name']=before['name']
    else:after.pop('name')
    assert after==before
before=json.loads(source('.github/workflows/_native-foundation.yml'))['jobs']['native-foundation']
after=copy.deepcopy(ci['jobs']['native-versions']);after['if']=before['if'];after['name']=before['name'];assert after==before
linux=copy.deepcopy(ci['jobs']['native-linux']);linux['if']=old['jobs']['native-acceptance']['if'];linux['name']=old['jobs']['native-acceptance']['name'];assert linux==old['jobs']['native-acceptance']
mac=copy.deepcopy(ci['jobs']['native-macos']);before=old['jobs']['macos-claude']
assert mac['timeout-minutes']==110 and mac['runs-on']==before['runs-on']=='macos-15-intel'
assert mac['name']=='Native macOS all five and one shared cycle'
prior=json.loads(subprocess.check_output(['git','show','1567e37f^:'+path],cwd=ROOT))
hosts=prior['jobs']['macos-claude']['steps'][2]['run'].splitlines()[-1]
assert mac['steps'][2]['run']==before['steps'][2]['run'].replace('uv sync --locked --dev\n','uv sync --locked --dev\nuv run --locked python scripts/check_native_acceptance.py\n')+'\n'+hosts
assert mac['steps'][3]['run']=='''harness_failed=0
for harness_case in codex claude opencode pi antigravity cycle; do
  harness_client=$harness_case
  harness_suite=acceptance
  if [ "$harness_case" = cycle ]; then harness_client=codex; harness_suite=cycle; fi
  if uv run --locked --no-sync python scripts/run_native.py --manifest "$RUNNER_TEMP/git-harness-native/manifest.json" --client "$harness_client" --suite "$harness_suite" --report "reports/macos-native-acceptance-$harness_case.json"; then
    :
  else
    harness_failed=1
  fi
done
exit "$harness_failed"'''
assert mac['steps'][4]['if']=='always()'
assert mac['steps'][4]['with']=={'name':'macos-native-acceptance-all-${{ github.run_attempt }}','path':'works/reports/macos-native-acceptance-*.json','if-no-files-found':'error','retention-days':7}
for key in ('if','name','timeout-minutes'):mac[key]=before[key]
for index in (2,3,4):mac['steps'][index]=before['steps'][index]
assert mac==before
old_release=json.loads(source('.github/workflows/release.yml'))
assert release['jobs']['verify']=={'uses':'./.github/workflows/ci.yml'}
assert set(release['jobs'])=={'verify','identity','build','publish'}
assert release['jobs']['identity']==old_release['jobs']['identity']
assert release['jobs']['build']['needs']==['verify','identity'] and 'if' not in release['jobs']['build']
assert release['jobs']['publish']['needs']==['verify','identity','build']
after=copy.deepcopy(release['jobs']['build']);after['needs']=old_release['jobs']['build']['needs'];after['if']=old_release['jobs']['build']['if'];assert after==old_release['jobs']['build']
after=copy.deepcopy(release['jobs']['publish']);after['needs']=old_release['jobs']['publish']['needs'];assert after==old_release['jobs']['publish']
after=copy.deepcopy(release);after['jobs']=old_release['jobs'];assert 'pull_request' not in after['on'];after['on']['pull_request']=old_release['on']['pull_request'];assert after==old_release
checks={'exactly_two_workflows_CI_complete_gate_Release_single_reuse':True,'portable_matrix_lint_requirements_coverage_build_install_and_native_version_actions_steps_artifacts_bounds_exact':True,'Linux_native_job_entire_structure_exact_except_displayname_and_removed_diagnostic_condition':True,'Mac_only_standard_loop_map_accepted_hosts_percase_artifact_and_aggregate_bound_change':True,'Release_only_reuse_needs_and_duplicate_PR_trigger_changes_identity_permissions_first1_0_manual_guard_publish_steps_exact':True}
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert set(paths)=={'.github/workflows/_native-acceptance.yml','.github/workflows/_native-foundation.yml','.github/workflows/_portable.yml','.github/workflows/ci.yml','.github/workflows/release.yml','works/README.md','works/docs/testing.md','works/PUBLISHING.md','works/tests/unit/test_ci_release.py'},paths
checks['all_runtime_native_fixtures_helpers_profiles_pins_provider_protocol_wire_deadlines_runner_maps_specs_dependencies_exact']=True
import sys
sys.path.insert(0,str(Path.cwd()))
from tests.support.acceptance import acceptance_nodes,antigravity_timing,claude_timing,codex_timing,cycle_timing,opencode_timing,pi_timing
bounds={'codex':codex_timing()['runner'],'claude':claude_timing()['runner'],'opencode':opencode_timing()['runner'],'pi':pi_timing()['runner'],'antigravity':sum(antigravity_timing(**{flag:True})['capsule'] for flag in ('checkpoint_only','delivery_only'))+antigravity_timing()['default'],'cycle':cycle_timing()['runner']}
assert sum(bounds.values())==5872 and sum(bounds.values())+12*60<=110*60
checks['operative_outer_limits_once_total5872_plus12min_setup_fit110min']=True
nodes={client:acceptance_nodes(client) for client in ('codex','claude','opencode','pi','antigravity')}
assert [len(value) for value in nodes.values()]==[1,3,4,1,2]
checks['same_current_component_nodes11_plus_exact_one_shared_cycle']=True
assert source('LICENSE')==subprocess.check_output(['git','show','HEAD:LICENSE'],cwd=ROOT)
checks['committed_LICENSE_unchanged_from_baseline']=True
print(json.dumps({'baseline':BASE,'checks':checks,'outer_bounds_seconds':bounds,'aggregate_seconds':5872,'setup_reserve_seconds':720,'job_minutes':110,'component_nodes':nodes,'expected_normal_native_tests_each_OS':12,'Native_invocations':0,'job_steps_and_actions_copied_not_reimplemented':True,'qualification':'standard aggregate wiring source/synthetic verification only; exact releaseCI later executes required same selection'},indent=2))
