Feature: Direct hook calls remain compatible after Git Harness upgrades
  @R1
  Scenario Outline: A configured hook survives a package upgrade
    Given a generated Git Harness callback for <harness>
    And its installed executable and module entry point remain available
    When Git Harness is upgraded without regenerating that callback
    Then the callback performs its supported operation
    And it does not reject the installed version or package bytes

    Examples:
      | harness     |
      | Codex       |
      | Claude Code |
      | OpenCode    |
      | Pi          |
      | Antigravity |

  @R1
  Scenario: Previously supported hook payload remains accepted
    Given a previously supported native hook payload with its essential identity data
    When the new Git Harness handler receives that payload
    Then it performs the same supported lifecycle operation
    And unknown optional fields do not fail that operation

  @R1
  Scenario: Missing essential hook data ends only the affected operation
    Given a hook payload without data essential to its requested operation
    When no supported verified source supplies that data
    Then that operation returns a clear error
    And it does not report success or mutate an unrelated session
