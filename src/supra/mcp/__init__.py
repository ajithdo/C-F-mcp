# SPDX-License-Identifier: MIT
"""supra MCP server — exposes core supra tools via Model Context Protocol.

This package contains the MCPServer implementation, tool schemas,
prompt templates, and resource endpoints for IDE/agent integration.

Entry points:
    - ``supra mcp run``  — stdio transport (Claude Desktop, Cursor, etc.)
    - ``supra serve``    — HTTP/SSE transport (Supra Studio, web clients)
"""

from __future__ import annotations
