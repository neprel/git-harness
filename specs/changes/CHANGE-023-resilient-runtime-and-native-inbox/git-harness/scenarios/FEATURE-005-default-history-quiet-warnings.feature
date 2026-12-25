Feature: Automatic managed history and quiet warning output

  @FEATURE005 @R1 @R5
  Scenario Outline: Normal run enables shared history without manual sync
    Given <target> has no common history index
    When a normal managed run completes a conversation and exits normally
    Then common history contains its canonical conversation
    And a later unchanged synchronization adds no duplicate events

    Examples:
      | target                        |
      | a fresh target                |
      | an existing configured target |

  @FEATURE005 @R1 @FEATURE002 @R5
  Scenario Outline: Inspection does not enable history
    Given a target has no common history index
    When <inspection> completes
    Then no common history or diagnostic log is created

    Examples:
      | inspection             |
      | check                  |
      | run --print            |
      | sync --dry-run         |
      | configuration dry-run  |

  @FEATURE003 @R6 @FEATURE001 @R3
  Scenario: Compatible optional native fields do not flood command output
    Given a supported operation encounters additional nonessential native fields
    When the normal command completes successfully
    Then ordinary output contains no nonfatal warning lines
    And existing structured warning fields retain their contract
    And available existing diagnostic logging retains the warning

  @FEATURE003 @R6 @FEATURE001 @R3
  Scenario: Essential missing data remains an actionable command error
    Given the operation lacks essential recipient data with no verified substitute
    When the command executes
    Then that command fails with its clear error and existing exit status
    And the native session and unrelated workers remain running

  @FEATURE005 @R4 @R5
  Scenario: Periodic history does not depend on normal exit
    Given a managed native conversation has persisted a completed message and reply
    When a five-second checkpoint opportunity occurs
    Then the supported completed pair appears once in common history
    When the managed parent is killed and later run starts
    Then startup catch-up imports any later persisted suffix once
    And no previous clean-exit receipt is required

  @FEATURE005 @R4 @R5
  Scenario: A partial native record waits without losing committed history
    Given common history contains a valid canonical prefix
    And the native writer has only partly written its next record
    When a scheduled checkpoint runs
    Then common history retains the valid prefix
    And the incomplete record is not published as completed conversation
    And the next supported complete checkpoint can catch it up

  @FEATURE005 @R4 @R5
  Scenario: An older parent cannot publish itself as current
    Given the user continued with a newer managed selection
    When an older parent's tick or finalizer runs
    Then it cannot replace the latest selection
    And it cannot append a divergent conversation into the common linear history
    And its native transcript is not deleted or rewritten
