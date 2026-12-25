Feature: Stable logical identity without duplicated ownership machinery

  @FEATURE002_R2 @FEATURE002_R4
  Scenario Outline: Restart retains history without a clean exit receipt
    Given a valid logical agent ID and saved common conversation
    And the previous client ended by <ending>
    When the remembered or explicitly selected harness starts
    Then logical identity and saved conversation remain
    And no previous owner generation or exit receipt is required
    And supported persisted native suffixes are caught up

    Examples:
      | ending          |
      | normal exit     |
      | terminal close  |
      | tmux loss       |
      | process kill    |
      | computer reboot |

  @FEATURE002_R2 @FEATURE003_R5
  Scenario: Ownership removal is not a renamed ledger
    Given a legacy target has saved ownership and native read-origin metadata
    When the simplified lifecycle is used
    Then necessary conversation origins remain recoverable
    And no replacement owner epoch or activation registry is created
    And conversation history and stable agent ID are preserved

  @FEATURE002_R3 @FEATURE003_R5 @FEATURE004_R4
  Scenario: An old callback has only its captured worker handles
    Given a native process selected A then B then A
    And the latest selection has new worker resources
    When an old callback arrives
    Then it cannot adopt or stop the new workers
    And no persistent generation ledger is required

  @FEATURE002_R4
  Scenario: Continue uses the native client mode
    Given a matching native session is actually running
    When the user chooses Continue
    Then the requested client uses supported native resume or attach
    And it does not silently fork or bypass native refusal
    And the latest Git Harness selection receives subsequent messages and history checkpoints

  @FEATURE003_R5 @FEATURE009_R1
  Scenario: Shared OpenCode view exit does not cancel another view
    Given two frontends share one native OpenCode conversation
    When one managed frontend closes
    Then Git Harness does not interrupt that conversation
    And the other frontend and server remain running
    And the original native conversation remains available

  @FEATURE003_R5 @FEATURE007_R1
  Scenario: A joined Codex backend is not owned by the new view
    Given a managed frontend joined an existing Codex backend
    When that frontend closes
    Then only its connection and captured resources are cleaned up
    And the shared backend and other views remain running
