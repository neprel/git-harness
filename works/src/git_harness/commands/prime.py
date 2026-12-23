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
uvx git-harness mcp
uvx git-harness prime
uvx git-harness --help
```

Workers are foreground unless `--background` (`-b`). Save with `--name NAME --save`;
stop keeps definitions; `--remove NAME` deletes after verified stop. Managed run
restores missing triggers once. Inactivity is quiet time, not task status.

MCP exposes tools over stdio. Worker tools detach; run opens a new owned tmux
window. CLI run stays interactive. Use `--from .` when a reply is needed; reply
with the received `from` value as `--target`. Transport acceptance is not inference
completion. Unknown/admitted operations must not be retried blindly.

Run and explicit sync enable history. Exit normally before deliberately including
portable history files in Git; generated rules ignore them by default. Keep private
runtime/account files local. Receiving run uses its own profile/model. See the CLI,
watcher, timer and history guides for options and limits.

"""


class PrimeCommand:
    name = "prime"
    description = "Print concise session usage."

    def configure(self, parser: ArgumentParser) -> None:
        pass

    def execute(self, args: Namespace) -> int:
        print(PRIME, end="")
        return ExitCode.SUCCESS
