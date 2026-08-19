"""Shared command runner: executes a make target after sourcing the dev-tools config.

Every tool returns a status dict; this helper captures stdout/stderr/exit_code and
never raises out (template convention, plan Sec 3/4.1).
"""
from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from rhoso_accel_mcp.src.settings import settings
from rhoso_accel_mcp.utils.pylogger import get_python_logger

logger = get_python_logger()


def resolve_devtools_dir() -> Path:
    """Return the dev-tools directory to use, cloning or refreshing as needed.

    If DEVTOOLS_DIR is set, use it as-is (your own configured checkout).
    Otherwise emulate the Makefile prerequisite pattern for DEVTOOLS_CLONE_DIR:
      - absent  -> git clone <repo>
      - present -> git remote update && git checkout origin/main  (refresh)
    Raises RuntimeError if the directory cannot be provided.
    """
    if settings.DEVTOOLS_DIR:
        return Path(settings.DEVTOOLS_DIR)

    clone_dir = Path(settings.DEVTOOLS_CLONE_DIR)

    if not (clone_dir / ".git").is_dir():
        logger.info("cloning %s -> %s", settings.DEVTOOLS_REPO_URL, clone_dir)
        proc = subprocess.run(
            ["git", "clone", settings.DEVTOOLS_REPO_URL, str(clone_dir)],
            capture_output=True, text=True, timeout=settings.COMMAND_TIMEOUT,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"failed to clone {settings.DEVTOOLS_REPO_URL}: {proc.stderr.strip()}"
            )
    else:
        logger.info("refreshing existing checkout at %s", clone_dir)
        proc = subprocess.run(
            ["bash", "-c", "git remote update && git checkout origin/main"],
            cwd=str(clone_dir), capture_output=True, text=True,
            timeout=settings.COMMAND_TIMEOUT,
        )
        if proc.returncode != 0:
            # Refresh failure is non-fatal — fall back to the existing checkout.
            logger.warning("refresh failed, using existing checkout: %s",
                           proc.stderr.strip())
    return clone_dir


def _config_path(devtools_dir: Path) -> Path:
    """Resolve DEVTOOLS_CONFIG against the dev-tools dir if it is relative."""
    cfg = Path(settings.DEVTOOLS_CONFIG)
    if not cfg.is_absolute():
        cfg = devtools_dir / cfg
    return cfg


def run_make(target: str, extra_vars: Dict[str, str] | None = None) -> Dict[str, Any]:
    """Run `make <target>` in DEVTOOLS_DIR after sourcing the config file.

    Returns {"status", "command", "stdout", "stderr", "exit_code"} and never raises.
    extra_vars are passed as make VAR=value overrides.
    """
    try:
        devtools_dir = resolve_devtools_dir()
    except Exception as exc:
        return {
            "status": "error",
            "message": f"could not obtain dev-tools checkout: {exc}",
            "command": f"make {target}",
            "stdout": "",
            "stderr": "",
            "exit_code": None,
        }
    if not devtools_dir.is_dir():
        return {
            "status": "error",
            "message": f"dev-tools directory does not exist: {devtools_dir}",
            "command": f"make {target}",
            "stdout": "",
            "stderr": "",
            "exit_code": None,
        }

    make_cmd: List[str] = ["make", target]
    if extra_vars:
        make_cmd += [f"{k}={v}" for k, v in extra_vars.items()]

    # Source configs/sno.local.sh (if present) so make sees SNO_* / VAULT_* exports,
    # then exec make. Missing config is not fatal — some targets need no config.
    cfg = _config_path(devtools_dir)
    source_prefix = f"[ -f {shlex.quote(str(cfg))} ] && . {shlex.quote(str(cfg))}; "
    shell_cmd = source_prefix + " ".join(shlex.quote(c) for c in make_cmd)

    logger.info("running: %s (cwd=%s)", shell_cmd, devtools_dir)
    try:
        proc = subprocess.run(
            ["bash", "-c", shell_cmd],
            cwd=str(devtools_dir),
            env=os.environ.copy(),
            capture_output=True,
            text=True,
            timeout=settings.COMMAND_TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:
        logger.error("timeout after %ss: make %s", settings.COMMAND_TIMEOUT, target)
        return {
            "status": "error",
            "message": f"Timed out after {settings.COMMAND_TIMEOUT}s",
            "command": " ".join(make_cmd),
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
            "exit_code": None,
        }
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("failed to launch make %s", target)
        return {
            "status": "error",
            "message": str(exc),
            "command": " ".join(make_cmd),
            "stdout": "",
            "stderr": "",
            "exit_code": None,
        }

    logger.info("make %s exit=%s", target, proc.returncode)
    return {
        "status": "success" if proc.returncode == 0 else "error",
        "command": " ".join(make_cmd),
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "exit_code": proc.returncode,
    }
