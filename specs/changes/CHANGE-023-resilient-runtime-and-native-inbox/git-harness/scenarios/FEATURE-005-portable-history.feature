Feature: Continue common history across computers and harnesses

  @R2 @R4 @R5
  Scenario: Git handoff needs no native files from the source computer
    Given a completed conversation was checkpointed when the first harness exited
    And its shared history was committed and pushed
    And another computer pulled that history without ignored runtime or native files
    And the receiving target has no conflicting actual native writer
    When the user runs the selected receiving harness
    Then a new local native session receives the saved conversation context
    And it uses the receiving target and current native profile and model
    And no source-computer native path or remote inactivity proof is required
    And the imported prefix is not appended again as new conversation

  @R4 @R5
  Scenario: Continue locally after a portable import
    Given a portable snapshot has a verified receiving local materialization
    When the user repeats an unchanged run after normal exit
    Then the validated local session is reused
    And no duplicate canonical events are appended

  @R4 @R5
  Scenario: Local unresolved import cannot be overwritten by a snapshot
    Given the receiving target has an unresolved local import
    When the user runs with a valid portable snapshot
    Then the command reports the existing local conflict or uncertainty
    And it does not repeat the uncertain import or erase its recoverable candidate
    And it can offer a disclosed valid saved-history continuation where supported

  @R2 @R4
  Scenario: Preview preserves legacy and local state
    Given valid existing version1 history and captured local bindings
    When the user previews a run or synchronization
    Then no shared history or local bindings are changed

  @R2 @R3
  Scenario: Shared metadata excludes native origins
    Given a native conversation contains user text mentioning an absolute path
    When the conversation is checkpointed in the portable format
    Then its shared metadata contains no machine-local native origin or process data
    And the original conversation text and provenance are preserved
