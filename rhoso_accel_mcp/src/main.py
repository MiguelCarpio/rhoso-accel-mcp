"""Entrypoint: start the rhoso-accel MCP server over the configured transport."""
from __future__ import annotations

from rhoso_accel_mcp.src.mcp import RhosoMCPServer
from rhoso_accel_mcp.src.settings import settings
from rhoso_accel_mcp.utils.pylogger import get_python_logger

logger = get_python_logger()


def main() -> None:
    server = RhosoMCPServer()
    transport = settings.TRANSPORT.lower()
    if transport == "stdio":
        logger.info("starting rhoso-accel MCP on stdio")
        server.mcp.run(transport="stdio")
    elif transport == "http":
        logger.info("starting rhoso-accel MCP on http://%s:%s", settings.HOST, settings.PORT)
        server.mcp.run(transport="http", host=settings.HOST, port=settings.PORT)
    else:
        raise SystemExit(f"Unknown TRANSPORT: {settings.TRANSPORT!r} (use 'stdio' or 'http')")


if __name__ == "__main__":
    main()
