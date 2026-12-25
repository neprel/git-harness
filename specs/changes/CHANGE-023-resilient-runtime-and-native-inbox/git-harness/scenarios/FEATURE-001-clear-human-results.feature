Feature: Clear truthful human results
  @R3
  Scenario: Submitted message has common short output
    Given a verified delivery returns accepted
    When the caller uses normal human output
    Then stdout says "Message sent."
    And no adapter, transport or absolute descriptor path is printed
    And exit status is zero without claiming completed work

  @R3
  Scenario: Complete supported submission needs no extra receipt
    Given the selected native transport completes the supported message submission
    And it supplies no application acknowledgement
    When the command returns
    Then stdout says "Message sent."
    And exit status is zero without claiming model completion
    And no receipt listener or retry is started

  @R3
  Scenario: Partial write has an unknown outcome
    Given a message write fails after some bytes may have been submitted
    When the command returns
    Then stderr says "Message status unknown."
    And exit status remains five
    And no automatic retry or fallback occurs

  @R3
  Scenario: Native readiness cannot be verified for a built-in
    Given the built-in native connection or selected-session readiness is unknown before submission
    When a message is requested
    Then no native write or terminal delivery is attempted
    And a short common native-readiness reason is shown
    And the agent is not described as confirmed offline

  @R3
  Scenario: Diagnostic and machine modes retain meaning
    Given a result has safe underlying diagnostics and existing structured fields
    When verbose or an existing JSON mode is explicitly selected
    Then the requested safe details or stable structured fields remain available
    And ordinary quiet mode still leaves errors visible

  @R3
  Scenario: Built-in native delivery unavailable
    Given a built-in adapter declares native SEND capability
    And its native connection is missing or unavailable
    When a message is requested
    Then no terminal capture, paste or Enter is attempted
    And the caller receives the truthful short native-unavailable result

  @R3
  Scenario: Shared fallback belongs only to a future adapter without native SEND
    Given a future test adapter declares no native SEND capability
    And the existing shared fallback proves the intended recipient and safe submission
    When definite non-delivery permits fallback
    Then literal text is pasted completely
    And a separate Enter submits it to the same verified recipient
    And uncertainty never triggers a retry
