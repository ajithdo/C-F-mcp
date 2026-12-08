# SPDX-License-Identifier: MIT
"""Exercise the no-spend image upscale guard through a real stdio server."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.e2e
@pytest.mark.e2e_auth
@pytest.mark.asyncio
async def test_stdio_no_spend_refuses_4k_without_a_profile(tmp_path: Path) -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "supra", "mcp", "run", "--no-spend"],
        cwd=tmp_path,
        env={"SUPRA_CLI_HOME": str(tmp_path), "SUPRA_CLI_TELEMETRY": "0"},
    )
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as session:
        await session.initialize()
        result = await session.call_tool(
            "supra_upscale_image",
            {"media_id": "3a56bb5e-92a2-44f4-9992-3c6a9bf0cd14", "scale": "4K"},
        )
        assert result.is_error
        assert result.structured_content is not None
        error = result.structured_content["error"]
        assert error["type"] == "https://ajithdo.github.io/C-F-mcp/errors/configuration"
        assert "no-spend" in error["detail"]
        assert error["charged"] == "no"


@pytest.mark.e2e
@pytest.mark.e2e_auth
@pytest.mark.asyncio
async def test_stdio_no_spend_from_a_dotenv_file_hides_the_spend_tools(tmp_path: Path) -> None:
    """#1700: SUPRA_MCP_NO_SPEND=1 in the server's working-directory .env, not in its
    environment and without --no-spend, still keeps the credit-spending tools unlisted."""
    (tmp_path / ".env").write_text("SUPRA_MCP_NO_SPEND=1\n", encoding="utf-8")
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "supra", "mcp", "run"],
        cwd=tmp_path,
        env={"SUPRA_CLI_HOME": str(tmp_path / "home"), "SUPRA_CLI_TELEMETRY": "0"},
    )
    async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as session:
        await session.initialize()
        names = {tool.name for tool in (await session.list_tools()).tools}
    assert "supra_list_models" in names
    assert not names & {
        "supra_generate_image",
        "supra_generate_video",
        "supra_upscale_video",
        "supra_extend_video",
        "supra_edit_video",
    }
