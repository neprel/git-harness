"""Print concise session usage."""

from argparse import ArgumentParser, Namespace

from ..errors import ExitCode

PRIME = """# Git Harness

Targets default to `.`. Use a directory or its agent.json file.

```sh
uvx git-harness init
uvx git-harness check --target PATH
uvx git-harness run --harness codex
uvx git-harness message --target PATH --from . "TEXT"
uvx git-harness watcher --path "tasks/**/*.md" -b
uvx git-harness timer --every 1m -b
uvx git-harness stop
uvx git-harness sync --harness claude
uvx git-harness config --config-dir .
uvx git-harness prime
uvx git-harness --help
```

Workers run in the foreground unless `--background` (`-b`) is set. Stop ends
workers, not the harness. Run is interactive. Use `--from .` when a reply is
needed; reply with the received `from` value as `--target`. Transport acceptance
does not prove the agent processed a message. Normal run and explicit sync enable history;
review privacy before transferring context. Native capabilities require verified
adapters and trusted lifecycle integration.
For another computer: exit the source harness normally, commit/push shared
history, pull it on the receiver, then run the chosen harness. Context continues
with the receiver's local profile/model; no separate export/import is needed.
Keep ignored runtime and native account files local; unresolved local imports
remain guarded.
"""


class PrimeCommand:
    name = "prime"
    description = "Print concise session usage."

    def configure(self, parser: ArgumentParser) -> None:
        pass

    def execute(self, args: Namespace) -> int:
        print(PRIME, end="")
        return ExitCode.SUCCESS
