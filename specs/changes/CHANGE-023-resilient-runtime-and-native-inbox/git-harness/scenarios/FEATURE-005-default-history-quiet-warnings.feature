Feature: Five-second native history collection without runtime progress files

  @FEATURE005_R1 @FEATURE005_R5
  Scenario: Unchanged source is cheap
    Given a selected managed native frontend and saved common history
    When five-second collection opportunities occur without native changes
    Then cheap native change detection avoids repeated full parsing
    And no unchanged history or progress file is written
    And native input and output remain responsive

  @FEATURE005_R3 @FEATURE005_R5
  Scenario: Changed source merges records rather than collection positions
    Given saved events and a native source containing older and newer additions
    When the changed source is collected twice
    Then all supported complete events appear once in chronological common order
    And repeated identical text with distinct native identities remains distinct
    And no cursor or consumed-prefix file is required

  @FEATURE005_R4 @FEATURE005_R5
  Scenario: Restart catches up after the parent was killed
    Given native storage has persisted turns after the last collection
    And the managed parent was killed or the computer rebooted
    When the next managed run collects the known source
    Then supported saved turns are merged without duplicates
    And no previous process or clean-exit receipt is required

  @FEATURE005_R5
  Scenario: Partial data waits without freezing the client
    Given a selected native source contains a partial streaming record
    When a collection opportunity occurs
    Then only complete supported records are saved
    And a later opportunity collects the completed record
    And reads do not overlap or accumulate

  @FEATURE005_R5
  Scenario: SQLite changes can be in the WAL
    Given new native history committed to a SQLite WAL
    And the main database file timestamp is unchanged
    When collection checks the selected native database
    Then the new supported records are found using a consistent database read

  @FEATURE005_R3
  Scenario: Time merge retains distinct continuations
    Given two saved supported continuations have interleaving record timestamps
    When common history is merged
    Then their event union is ordered by time with deterministic ties
    And no native branch file is rewritten
    And conflicting content for one identity is reported without overwriting it
