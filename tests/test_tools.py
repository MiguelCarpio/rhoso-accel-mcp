"""Tests for the devtools tools (no real make execution)."""
from __future__ import annotations

from rhoso_accel_mcp.src.tools import devtools_tool as dt


def test_all_tools_registered():
    # Every tool in ALL_TOOLS is a callable with a docstring metadata block.
    assert dt.ALL_TOOLS
    for fn in dt.ALL_TOOLS:
        assert callable(fn)
        assert fn.__doc__ and "TOOL_NAME=" in fn.__doc__


def test_destructive_tools_refuse_without_confirm():
    # confirm-guarded tools must not run make when confirm is False.
    guarded = [
        dt.devtools_deploy_sno,
        dt.devtools_install_lvm_operator,
        dt.devtools_deploy_openstack_operator,
        dt.devtools_configure_eso_authentication,
    ]
    for fn in guarded:
        result = fn()  # confirm defaults to False
        assert result["status"] == "error"
        assert "confirm=true" in result["message"]
        assert result["exit_code"] is None


def test_safe_tools_call_run_make(monkeypatch):
    calls = []

    def fake_run_make(target, extra_vars=None):
        calls.append(target)
        return {"status": "success", "command": f"make {target}",
                "stdout": "", "stderr": "", "exit_code": 0}

    monkeypatch.setattr(dt, "run_make", fake_run_make)
    assert dt.devtools_show_config()["status"] == "success"
    assert dt.devtools_validate_config()["status"] == "success"
    assert calls == ["show_config", "validate_config"]


def test_confirmed_destructive_tool_calls_run_make(monkeypatch):
    calls = []
    monkeypatch.setattr(
        dt, "run_make",
        lambda target, extra_vars=None: calls.append(target) or {
            "status": "success", "command": f"make {target}",
            "stdout": "", "stderr": "", "exit_code": 0},
    )
    assert dt.devtools_deploy_sno(confirm=True)["status"] == "success"
    assert calls == ["deploy_sno"]
