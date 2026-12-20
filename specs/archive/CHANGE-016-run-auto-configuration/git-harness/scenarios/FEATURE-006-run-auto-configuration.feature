Feature: Configure the selected harness as part of run

  @R1 @R6
  Scenario: Explicit first launch needs no separate setup command
    Given a target has no registration or managed integrations
    When the user runs that target with an explicit supported harness
    Then the selected harness integrations are installed at its launch directory
    And unrelated harnesses and user settings are preserved
    And the selected harness starts through the normal registration flow

  @R1 @R6
  Scenario: Saved harness selection reuses unchanged configuration
    Given a valid target registration selects a harness
    And its required integration files are already correct
    When the user runs without a harness option
    Then the saved harness is selected
    And no integration file is rewritten
    And normal guarded resume and history behavior applies

  @R1
  Scenario: Neither explicit nor saved selection is available
    Given the selected target has no registration
    When the user runs without a harness option
    Then the command reports that a harness selection is required
    And it installs no configuration and launches no native process

  @R1 @R6
  Scenario: Explicit switch configures only the requested receiving harness
    Given a target has a valid saved source harness
    When the user runs with a different explicit harness
    Then the requested receiving harness setup is ensured
    And approved history and ownership rules govern the switch
    And native trust is not granted automatically

  @R1 @R6
  Scenario: Invalid user configuration prevents launch
    Given a required native configuration file has invalid structure
    When the user runs the selected harness
    Then the command reports the configuration error
    And it does not overwrite that file or launch the harness

  @R1 @R6
  Scenario: Preview reports setup and launch without mutation
    Given the selected harness needs project integration setup
    When the user runs with an explicit harness and print mode
    Then the setup and launch work are described
    And configuration, registration, history and runtime files are unchanged

  @R1
  Scenario: An explicit target configures its own launch directory
    Given the command is invoked outside the selected target
    When the user runs that target with an explicit harness
    Then setup uses the resolved target launch directory
    And the caller's unrelated directory is unchanged
