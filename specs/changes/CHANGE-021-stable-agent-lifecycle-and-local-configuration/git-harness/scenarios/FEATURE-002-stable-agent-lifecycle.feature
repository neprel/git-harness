Feature: Stable logical agent identity and bounded managed exit
  A target keeps its public identity while private generations isolate runtimes.

  @R2 @R3
  Scenario: Restart and switch retain logical identity
    Given a target has a valid logical agent ID and an inactive native owner
    When a new managed runtime starts or switches harness
    Then its public agent ID is unchanged
    And its verified private ownership generation is fresh
    And only predecessor-owned workers are retired

  @R3
  Scenario: Same-process return cannot revive an old callback
    Given one native process selected A then B then A again
    And all selections retain the same logical agent ID
    When an original A cleanup callback arrives
    Then it cannot update the new A generation or stop its workers

  @R3
  Scenario: Same public bytes still commit exactly one owner generation
    Given a successor descriptor has the same public bytes as its predecessor
    When private ownership publication is interrupted
    Then recovery selects only a committed generation or reports uncertainty
    And retained history locators and successor workers are preserved

  @R4
  Scenario: Managed OpenCode quit stops pending work in its captured session
    Given the managed target owns a running OpenCode session on a shared server
    And another session is also running
    When the managed foreground quits normally
    Then only the captured session is interrupted once without resumption
    And actual inactivity is confirmed before guarded history checkpoint
    And its original workers stop
    And the shared server and other session remain running

  @R4
  Scenario: A successor or ambiguous interrupt prevents unsafe finalization
    Given managed OpenCode exit has a captured original generation
    When that generation changes or the native interrupt outcome is uncertain
    Then no successor or unrelated session is interrupted
    And no false final checkpoint or automatic mutating retry is published

  @R4
  Scenario: Same-session work restarts during final export
    Given managed OpenCode exit confirmed the captured session inactive
    When activity restarts during final export or an observation is unknown
    Then finalization reports non-success
    And it does not repeat the interrupt or publish a false final checkpoint
