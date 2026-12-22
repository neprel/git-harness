"""Explicit stdio entry; ordinary CLI startup does not import the SDK."""

from argparse import ArgumentParser, Namespace

from ..defaults import DEFAULTS
from ..validation import nonempty


class McpCommand:
    name = "mcp"
    description = "Serve the operational CLI tools over project-local MCP stdio."

    def configure(self, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--target",
            type=nonempty,
            default=DEFAULTS.target,
            help="default tool target; fixed relative to server startup cwd",
        )

    def execute(self, args: Namespace) -> int:
        import asyncio
        import os

        from ..mcp_server import Facade, serve

        asyncio.run(serve(Facade(args.launch_directory, args.target, dict(os.environ))))
        return 0
