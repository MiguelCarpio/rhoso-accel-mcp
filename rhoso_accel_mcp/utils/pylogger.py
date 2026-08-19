"""Structured logging helper (template convention: utils/pylogger.py)."""
from __future__ import annotations

import logging
import os

_CONFIGURED = False


def get_python_logger(name: str = "rhoso_accel_mcp") -> logging.Logger:
    """Return a process-wide configured logger.

    Level is taken from the LOG_LEVEL env var (default INFO). Logs go to stderr
    so they never contaminate stdio MCP transport on stdout.
    """
    global _CONFIGURED
    if not _CONFIGURED:
        level = os.environ.get("LOG_LEVEL", "INFO").upper()
        logging.basicConfig(
            level=getattr(logging, level, logging.INFO),
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )
        _CONFIGURED = True
    return logging.getLogger(name)
