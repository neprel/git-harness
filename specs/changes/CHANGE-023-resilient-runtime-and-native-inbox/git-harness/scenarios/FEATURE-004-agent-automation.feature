Feature: Recipient-oriented notifications and saved agent automation
  Current native selection, delivery and history rules continue to apply.

  @FEATURE004_R1
  Scenario: Watch from the repository root for a nested agent
    Given the target agent launches from agents/assistant/1
    And the watcher starts at the repository root with path watch.txt
    When watch.txt changes
    Then its event path is ../../../watch.txt
    And matching still uses the original watcher working directory

  @FEATURE004_R1
  Scenario: Include several paths and ignore generated files
    Given a watcher includes src/**/*.py and docs/**/*.md
    And ignores **/__pycache__/**
    When included and ignored files change
    Then only included nonignored changes are notified
    And moves and rescan patterns use the recipient launch-directory base

  @FEATURE004_R5
  Scenario: One reminder during a long quiet period
    Given an inactivity watcher has a thirty-minute quiet period
    When no matching activity occurs for ninety minutes
    Then one inactivity notification is generated
    When a matching file changes
    And another thirty-minute quiet period completes
    Then one new inactivity notification is generated

  @FEATURE004_R5
  Scenario: Activity resumes before a deferred reminder is admitted
    Given an inactivity notification has not been admitted because the target is busy
    When a matching filesystem change occurs
    Then the stale pending reminder is dropped
    And a fresh quiet interval begins

  @FEATURE004_R5
  Scenario: Inactivity admission becomes uncertain
    Given an inactivity notification may already have been admitted
    When its submission outcome is genuinely unknown after a partial or failed operation
    Then it is not automatically retried during that quiet period

  @FEATURE004_R6 @FEATURE002_R7
  Scenario: Save a live timer without changing runtime identity
    Given a verified running agent and unchanged history
    When its timer is saved with a unique name
    Then the definition is stored in agent.json and the timer starts
    And the current native selection, delivery, existing workers and history remain valid
    When the same definition is saved again
    Then no duplicate timer starts

  @FEATURE004_R6
  Scenario: Remove a saved trigger
    Given a saved watcher with a verified matching worker
    When its saved name is removed
    Then only that worker stops and its definition is deleted

  @FEATURE004_R6
  Scenario: Removing a trigger with unknown worker identity
    Given a saved watcher whose runtime worker cannot be safely identified
    When its saved name is removed
    Then configuration and runtime records are preserved
    And the operation reports uncertainty without signaling a process

  @FEATURE006_R7
  Scenario: Restore after stopping for travel
    Given saved watcher and timer definitions
    And their workers and agent were stopped normally
    When a later managed run verifies its new native registration
    Then missing saved workers start detached for that native selection
    And existing equivalent current workers are not duplicated
    And missed offline ticks or inactivity notifications are not replayed
    And no native hook waits for worker or endpoint initialization

  @FEATURE006_R7
  Scenario: Partial operational restoration failure
    Given a native TUI is running and one saved trigger cannot start
    When another independent valid definition is restored
    Then that valid worker starts
    And the TUI remains usable
    And the failure is recorded without deleting its saved definition

  @FEATURE013_R2
  Scenario: MCP message input does not consume protocol input
    Given the project-local MCP server and a registered target
    When a multiline Unicode message tool call is followed by a check call
    Then the message text is unchanged and both calls receive protocol results
    And named exit and uncertainty semantics match the CLI

  @FEATURE013_R3
  Scenario: Disconnect does not become target cleanup authority
    Given an MCP tool started a worker for another live target owner
    When the requesting MCP server disconnects
    Then that disconnect alone does not stop or replay the target's worker

  @FEATURE013_R4
  Scenario: MCP starts an interactive agent in a separate terminal
    Given no conflicting live owner at the selected target
    When an MCP run call explicitly launches a harness
    Then a new owned tmux window runs the normal managed command
    And the existing caller window and MCP protocol streams are untouched
    And the result describes launch state rather than completed inference

  @FEATURE006_R8
  Scenario: Project-local tools preserve user settings during inbox migration
    Given an agent folder has unrelated MCP entries and an exactly recognized owned Git Harness Channels entry
    When selected Claude configuration is applied twice
    Then git-harness-tools is configured locally and idempotently
    And only the obsolete owned Channels entry is removed
    And unrelated entries and native consent remain unchanged
    And no global MCP registration is created
