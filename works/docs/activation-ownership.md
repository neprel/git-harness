# Retired activation ownership

The checkout removes the former optional activation/enrollment protocol and its
duplicate owner/intent ledger under CHANGE-023. Native discovery and actual
in-process association now supply current actions; exact created worker resources
remain a separate cleanup responsibility. No adapter should implement the retired
activation protocol or create its records.

The earlier design and its tests remain in Git history. Legacy read locations
are preserved without turning old process, boot or generation fields into current
authority. See [registration](registration.md), [worker resources](workers.md) and
[history storage](history.md) for the maintained interfaces.
