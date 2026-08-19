"""RhosoMCPServer: central tool registration (template convention)."""
from __future__ import annotations

from fastmcp import FastMCP

from rhoso_accel_mcp.src.tools.devtools_tool import ALL_TOOLS
from rhoso_accel_mcp.utils.pylogger import get_python_logger

logger = get_python_logger()


class RhosoMCPServer:
    """Wraps a FastMCP instance and registers every tool centrally."""

    def __init__(self, name: str = "rhoso-accel") -> None:
        self.mcp = FastMCP(name)
        self._register_mcp_tools()

    def _register_mcp_tools(self) -> None:
        for fn in ALL_TOOLS:
            self.mcp.tool()(fn)
        logger.info("registered %d tools", len(ALL_TOOLS))
