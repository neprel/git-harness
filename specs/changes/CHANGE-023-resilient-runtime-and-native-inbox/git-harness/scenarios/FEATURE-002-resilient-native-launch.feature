Feature: Native-informed launch without stale runtime vetoes

  @FEATURE001_R2 @FEATURE002_R4
  Scenario Outline: Shorthand reuses the normal launch workflow
    Given a valid target remembers Claude and its saved conversation
    When the user invokes <command>
    Then the normal run workflow selects <harness>
    And it preserves logical identity and supported conversation context

    Examples:
      | command                          | harness |
      | git-harness                      | Claude  |
      | git harness                      | Claude  |
      | git-harness --harness codex       | Codex   |
      | git-harness run --harness codex   | Codex   |

  @FEATURE001_R2 @FEATURE002_R4
  Scenario: A new interactive target asks which harness
    Given no saved harness or explicit harness choice
    When an interactive launch begins
    Then the user chooses a supported harness
    And only that harness is configured and started

  @FEATURE002_R4
  Scenario: Declining a real live-session warning changes nothing
    Given native discovery positively identifies a session in this target
    When the user cancels the Continue prompt
    Then no new native client starts
    And registration and common history remain unchanged

  @FEATURE002_R4
  Scenario: A stale previous-boot file is not a live-session veto
    Given a descriptor and valid saved history survived reboot
    And old ownership files are stale or unavailable
    When the selected harness is launched
    Then current native discovery determines actual live-session observations
    And stale proof does not require manual file deletion

  @FEATURE002_R4 @FEATURE005_R5
  Scenario: Saved-history continuation is explicit
    Given the latest native source cannot currently be read
    And a valid saved common snapshot exists
    When the user chooses to continue from saved history
    Then that supported snapshot is used without claiming it contains unavailable latest data
    And the original source and recovery data remain intact

  @FEATURE002_R4 @FEATURE003_R5
  Scenario: Native writer refusal stays a native result
    Given a second independent native writer is not supported by the selected client
    When Continue reaches native resume
    Then Git Harness reports a short native refusal
    And it does not forge ownership, silently fork or overwrite the source
