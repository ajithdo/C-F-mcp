Feature: supra config
  The configuration command edits the supra dotenv files without leaking a secret,
  corrupting a file, or getting locked out by a broken value.

  Scenario: A secret passed as an argument is refused
    Given an empty supra home
    When I run "supra config set SUPRA_CLI_LLM_API_KEY sk-test-1234567890"
    Then the exit code is 2
    And the output does not contain "sk-test-1234567890"
    And no .env file exists in the supra home

  Scenario: An invalid value leaves the file byte-identical
    Given the home .env contains "SUPRA_CLI_MAX_CREDITS=5" with CRLF line endings and a comment
    When I run "supra config set SUPRA_CLI_MAX_CREDITS -- -1"
    Then the exit code is 2
    And the home .env is byte-identical to before

  Scenario: The configuration command repairs a broken file
    Given the current directory .env contains "SUPRA_CLI_MAX_CREDITS=-1"
    And "supra docs" exits 11
    When I run "supra config unset SUPRA_CLI_MAX_CREDITS --local"
    Then the exit code is 0
    And "supra docs" exits 0
