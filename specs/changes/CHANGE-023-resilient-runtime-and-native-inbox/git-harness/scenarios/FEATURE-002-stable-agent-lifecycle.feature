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
    And the latest Git Harness selection receives subsequent messages and history collection

  @FEATURE003_R5 @FEATURE007_R1
  Scenario: Runtime simplification preserves established client launch behavior
    Given a working managed native launcher
    When duplicate runtime bookkeeping is removed
    Then its ordinary launch and resume mode is preserved
    And no new daemon or pre-created API thread is required
    And cleanup only acts on captured resources

  @FEATURE002_R2 @FEATURE005_R4
  Scenario: Removed runtime families stay removed
    Given valid native and portable history
    When a fresh or resumed managed run collects history
    Then no agent-runtime or index-runtime directory family is generated
    And no persistent source collection replaces those directories
