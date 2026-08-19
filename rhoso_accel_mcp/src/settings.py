"""Pydantic settings (template convention: config via settings.py + .env)."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Transport (FastMCP), consumed by any MCP client / AI agent:
    #   "stdio" — an agent running on this same machine, e.g. Claude CLI
    #             (talks over stdin/stdout).
    #   "http"  — an agent running elsewhere, e.g. an unattended job in Zuul CI;
    #             reachable over the network on HOST:PORT.
    TRANSPORT: str = "stdio"
    HOST: str = "127.0.0.1"
    PORT: int = 5001

    # Path to a local checkout of https://github.com/rhos-vaf/dev-tools whose
    # Makefile we wrap. If left empty, the server auto-clones the repo into
    # DEVTOOLS_CLONE_DIR on first use (reused thereafter). Set this to your own
    # configured checkout to run real deploys (see .env.example).
    DEVTOOLS_DIR: str = ""

    # Upstream repo + fallback clone location used when DEVTOOLS_DIR is empty.
    DEVTOOLS_REPO_URL: str = "https://github.com/rhos-vaf/dev-tools"
    DEVTOOLS_CLONE_DIR: str = "/tmp/dev-tools"

    # Config file sourced before each make invocation (configs/sno.local.sh convention).
    # Relative paths are resolved against the resolved dev-tools directory.
    DEVTOOLS_CONFIG: str = "configs/sno.local.sh"

    # Max seconds a single make target may run before we kill it.
    COMMAND_TIMEOUT: int = 3600

    LOG_LEVEL: str = "INFO"


settings = Settings()
