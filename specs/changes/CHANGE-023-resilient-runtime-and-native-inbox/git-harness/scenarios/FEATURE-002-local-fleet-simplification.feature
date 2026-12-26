@CHANGE017
Feature: A local fleet helper preserves ordinary TUI and conversation workflows

  @FEATURE002_R4 @FEATURE006_R1
  Scenario: Run configures only the selected harness
    Given a target without native integration configuration
    When I run it with an explicit supported harness
    Then only that harness integration is configured without granting native trust
    And its ordinary interactive TUI starts with the selected target

  @FEATURE002_R4
  Scenario: Noninteractive missing selection is an error
    Given no usable saved registration and no explicit harness
    When I run the target without an interactive terminal
    Then the command reports that a harness is required
    And no native client starts

  @FEATURE002_R3 @FEATURE008_R1
  Scenario: A successful switch registers Claude
    Given an inactive Codex session with completed conversation in a target
    When I start Claude and its real session is discovered
    Then the registration names Claude and its actual native session
    And the prior conversation is available to Claude

  @FEATURE008_R1 @FEATURE008_R2
  Scenario: Claude inbox and general MCP need no Channels bridge
    Given normal native consent and local cross-session messaging
    And Channels are not configured and feature fetching is disabled
    When the selected Claude session receives a Git Harness message
    Then the native inbox supplies that message to the same session
    And general project-local MCP tools remain separate and usable
    And no development Channels selection or notification server is started

  @FEATURE005_R5 @FEATURE002_R4
  Scenario: Empty session exits and starts again
    Given a managed session with no user turn and no saved conversation
    When I exit normally and run the target again
    Then empty history does not cause a final-sync failure
    And stale local state does not prevent the next native launch

  @FEATURE005_R4 @FEATURE005_R5
  Scenario: An inactive imported transcript contains new turns
    Given a verified imported prefix followed by normally appended native turns
    And the source native session is positively inactive
    When I switch to another harness
    Then the new turns are collected once before the switch
    And whole-file growth alone is not an activity conflict

  @FEATURE005_R3 @FEATURE005_R4
  Scenario: Conflicting content for an existing event identity is preserved as an error
    Given a saved event and a native event have the same identity but different content
    When I synchronize history
    Then the command reports the content conflict
    And neither source is overwritten or treated as empty

  @FEATURE007_R1 @FEATURE011_R7
  Scenario: Codex title generation does not invalidate the selected user session
    Given the selected Codex TUI is associated with its real main session
    And Codex also loads an auxiliary title session
    When I submit a question and hold its mock provider response pending
    Then native progress is observed for that question without a speed threshold
    And the main session remains the registration and delivery target

  @FEATURE003_R2 @FEATURE003_R3
  Scenario: Tmux fallback submits once
    Given a future adapter declares no native SEND capability
    And definite non-delivery permits shared fallback
    And the current recipient pane has a verified ready empty composer
    When the literal message is pasted and its exact text is verified
    Then a separate Enter is sent to that same pane
    And uncertain submission is never automatically retried

  @FEATURE003_R5 @FEATURE004_R3
  Scenario: An old callback cannot stop a new session's timer
    Given a new session owns a timer in the same target
    When a delayed exit callback from the old session arrives
    Then the new timer and current registration remain unchanged

  @FEATURE005_R2 @FEATURE005_R5
  Scenario: Continue a Git snapshot on another computer and harness
    Given the source session exited and portable history was committed and pushed
    And another checkout pulled the history without local runtime metadata
    When I run a different supported harness with its receiving model choice
    Then a new local native session loads the conversation once
    And portable metadata requires no source machine paths or process identity
    And the receiving model choice is preserved

  @FEATURE002_R4 @FEATURE011_R5
  Scenario: Preview is read only
    Given a target needing native setup and history materialization
    When I preview the run
    Then required setup and launch steps are described
    And configuration, history and local runtime files are unchanged

  @FEATURE002_R4 @FEATURE006_R1 @FEATURE006_R6
  Scenario: Saved harness selection reuses unchanged configuration
    Given a valid target registration selects a harness
    And its required integration files are already correct
    When the user runs without a harness option
    Then the saved harness is selected
    And no integration file is rewritten
    And normal resume and history behavior applies

  @FEATURE002_R4 @FEATURE006_R1 @FEATURE006_R6
  Scenario: Explicit switch configures only the requested receiving harness
    Given a target has a valid saved source harness
    When the user runs with a different explicit harness
    Then the requested receiving harness setup is ensured
    And approved history and native discovery rules govern the switch
    And native trust is not granted automatically

  @FEATURE002_R4 @FEATURE006_R1 @FEATURE006_R6
  Scenario: Invalid user configuration prevents launch
    Given a required native configuration file has invalid structure
    When the user runs the selected harness
    Then the command reports the configuration error
    And it does not overwrite that file or launch the harness

  @FEATURE002_R4 @FEATURE006_R1
  Scenario: An explicit target configures its own launch directory
    Given the command is invoked outside the selected target
    When the user runs that target with an explicit harness
    Then setup uses the resolved target launch directory
    And the caller's unrelated directory is unchanged

  @FEATURE002_R3 @FEATURE003_R5
  Scenario: Manual SID-only init preserves unknown descriptor registration
    Given no registration conflicts with the selected target
    And manual init has an explicit native session ID but no identified process
    When the registration is saved
    Then init succeeds with an ordinary descriptor
    And check reports availability unknown while runtime identity is unresolved
    And no verified live owner or callback authority is fabricated
    And hooks and managed startup still require actual native process identity
